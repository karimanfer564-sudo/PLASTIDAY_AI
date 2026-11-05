"""Charge un seul détecteur local. Aucun téléchargement pendant l'inspection."""
import base64
import hashlib
import io
import logging
import math
import os
import threading
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageDraw, ImageFont

from rules import evaluate_rule, load_rule
from schemas import Detection

logger = logging.getLogger(__name__)
GENERAL_WARNING = "Analyse indicative — modèle non entraîné pour les défauts industriels."
CUSTOM_WARNING = "Modèle personnalisé chargé : ses classes ne prouvent ni sa validation industrielle ni la conformité d'un produit."


class ModelUnavailable(Exception):
    pass


class ModelBusy(Exception):
    pass


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_yolo(path: Path):
    # Ces variables sont définies avant l'import d'Ultralytics.
    os.environ["YOLO_OFFLINE"] = "true"
    os.environ["YOLO_AUTOINSTALL"] = "false"
    os.environ["YOLO_VERBOSE"] = "false"
    root = path.parent.parent if path.parent.name == "models" else path.parent
    os.environ["YOLO_CONFIG_DIR"] = str(root / ".runtime" / "ultralytics")
    from ultralytics import YOLO, settings
    settings.update({"sync": False})
    return YOLO(str(path))


def normalize_names(raw) -> dict[int, str]:
    if isinstance(raw, list):
        raw = dict(enumerate(raw))
    if not isinstance(raw, dict) or not raw:
        raise ValueError("Le modèle ne contient pas de classes exploitables.")
    names = {int(k): str(v) for k, v in raw.items()}
    if any(k < 0 or not v.strip() for k, v in names.items()):
        raise ValueError("Classes invalides.")
    return names


def annotate(image: Image.Image, detections: list[Detection]) -> str:
    """Pillow dessine les seules boîtes issues de YOLO, sans télécharger de police."""
    output = image.copy()
    draw = ImageDraw.Draw(output)
    size = max(12, min(36, round(min(image.size) / 40)))
    font = ImageFont.load_default(size=size)
    line_width = max(2, size // 8)
    for index, detection in enumerate(detections, 1):
        x1, y1, x2, y2 = detection.box_xyxy
        draw.rectangle((x1, y1, x2, y2), outline="#0788D1", width=line_width)
        # Le nom exact (Unicode compris) figure dans la liste de résultats.
        label = f"#{index} {detection.confidence * 100:.1f}%"
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        width, height = right - left + 10, bottom - top + 8
        tx = max(0, min(x1, image.width - width))
        ty = max(0, y1 - height)
        draw.rectangle((tx, ty, tx + width, ty + height), fill="#0B1D33")
        draw.text((tx + 5, ty + 4 - top), label, font=font, fill="white")
    buf = io.BytesIO()
    output.save(buf, format="JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


class ModelService:
    def __init__(self, base_dir: Path, loader=None):
        self.base_dir = base_dir.resolve()
        self.loader = loader or load_yolo
        self.model = None
        self.model_id = None
        self.kind = "unavailable"
        self.sha256 = None
        self.names: dict[int, str] = {}
        self.warnings: list[str] = []
        self.diagnostic = None
        self.rule = None
        self.lock = threading.Lock()

    @property
    def ready(self) -> bool:
        return self.model is not None

    def load(self):
        self.model = None
        self.names = {}
        self.model_id = None
        self.kind = "unavailable"
        self.sha256 = None
        self.rule = None
        self.warnings = []
        self.diagnostic = None
        candidates = [(self.base_dir / "models" / "best.pt", "custom"),
                      (self.base_dir / "yolov8n.pt", "general")]
        found = False
        for path, kind in candidates:
            if not path.is_file():
                continue
            found = True
            identifier = path.relative_to(self.base_dir).as_posix()
            try:
                # Les liens vers un poids hors du projet sont refusés.
                if not path.resolve().is_relative_to(self.base_dir):
                    raise ValueError("Le poids doit se trouver dans le projet.")
                model = self.loader(path)
                if getattr(model, "task", None) != "detect":
                    raise ValueError("Cette version accepte uniquement les modèles YOLO de détection (task=detect).")
                names = normalize_names(model.names)
                digest = file_sha256(path)
                self.model, self.model_id, self.kind = model, identifier, kind
                self.names, self.sha256 = names, digest
                self.warnings.append(GENERAL_WARNING if kind == "general" else CUSTOM_WARNING)
                self.rule, rule_warning = load_rule(self.base_dir / "config" / "inspection_rules.json", names, kind, digest)
                if rule_warning:
                    self.warnings.append(rule_warning)
                return
            except Exception:
                logger.exception("Échec du chargement de %s", identifier)
                self.warnings.append(f"Impossible de charger {identifier}. Vérifiez son intégrité, la tâche de détection et la version d'Ultralytics dans le terminal.")
        self.diagnostic = ("Aucun poids local. Placez votre modèle de confiance dans models/best.pt ou exécutez python scripts/download_demo_model.py, puis redémarrez."
                           if not found else "Échec du chargement des modèles présents. Le diagnostic détaillé est dans le terminal ; voir README.md.")

    def inspect(self, image: Image.Image, threshold: float) -> dict:
        if not self.ready:
            raise ModelUnavailable()
        # YOLO n'est pas partagé entre inférences concurrentes : deuxième appel = 429.
        if not self.lock.acquire(blocking=False):
            raise ModelBusy()
        try:
            started = perf_counter()
            import cv2
            import numpy as np
            bgr = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
            results = self.model.predict(source=bgr, conf=threshold, imgsz=640, device="cpu",
                                         max_det=300, verbose=False, save=False, show=False)
            if len(results) != 1 or results[0].boxes is None:
                raise ValueError("Sortie de détection inattendue.")
            boxes = results[0].boxes
            coordinates = boxes.xyxy.cpu().tolist()
            confidences = boxes.conf.cpu().tolist()
            class_ids = boxes.cls.cpu().tolist()
            if not (len(coordinates) == len(confidences) == len(class_ids)):
                raise ValueError("Sortie YOLO incohérente.")
            detections = []
            for xyxy, conf, class_id in zip(coordinates, confidences, class_ids):
                if not math.isfinite(class_id) or int(class_id) != class_id:
                    raise ValueError("Identifiant de classe invalide.")
                class_id = int(class_id)
                if class_id not in self.names or len(xyxy) != 4 or not all(math.isfinite(v) for v in xyxy):
                    raise ValueError("Classe ou coordonnées invalides.")
                if not math.isfinite(conf) or not 0 <= conf <= 1:
                    raise ValueError("Score invalide.")
                if conf < threshold:
                    continue
                x1, y1, x2, y2 = xyxy
                if x2 <= x1 or y2 <= y1 or x1 < 0 or y1 < 0 or x2 > image.width + 0.01 or y2 > image.height + 0.01:
                    raise ValueError("Boîte hors image ou dégénérée.")
                detections.append(Detection(class_id=class_id, class_name=self.names[class_id],
                                            confidence=conf, box_xyxy=tuple(xyxy)))
            annotated = annotate(image, detections)
            warnings = list(self.warnings)
            if len(detections) >= 300:
                warnings.append("Limite de 300 détections atteinte : d'autres objets peuvent ne pas être affichés.")
            return {"model": self.model_id, "model_kind": self.kind, "model_sha256": self.sha256,
                    "confidence_threshold": threshold, "detection_count": len(detections),
                    "detections": detections, "annotated_image": annotated,
                    "processing_ms": round((perf_counter() - started) * 1000, 2),
                    "decision": evaluate_rule(self.rule, detections, threshold), "warnings": warnings}
        finally:
            self.lock.release()
