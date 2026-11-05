"""Téléchargement volontaire du modèle général officiel, sans envoi d'image."""
import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt"
TARGET = ROOT / "yolov8n.pt"


def main():
    if TARGET.exists():
        print("yolov8n.pt existe déjà. Aucun fichier n'a été remplacé.")
        print("Vérifiez-le avec : python scripts/inspect_model.py")
        return 0
    partial = TARGET.with_suffix(".pt.part")
    print("Téléchargement de YOLOv8n depuis le dépôt officiel Ultralytics…")
    print("Il s'agit d'un détecteur d'objets généraux, pas d'un modèle de défauts.")
    try:
        request = urllib.request.Request(URL, headers={"User-Agent": "PLASTIDAY-BTS/1.0"})
        count, digest = 0, hashlib.sha256()
        with urllib.request.urlopen(request, timeout=60) as response, partial.open("wb") as destination:
            while chunk := response.read(1024 * 1024):
                count += len(chunk)
                if count > 30 * 1024 * 1024:
                    raise ValueError("Téléchargement inattendu : plus de 30 Mio.")
                destination.write(chunk)
                digest.update(chunk)
        if count < 1024 * 1024:
            raise ValueError("Le fichier reçu est anormalement petit.")
        partial.replace(TARGET)
        print(f"Poids enregistrés : yolov8n.pt ({count} octets).")
        print(f"SHA-256 calculé : {digest.hexdigest()}")
        print("Redémarrez le serveur pour charger le modèle.")
        return 0
    except Exception as exc:
        partial.unlink(missing_ok=True)
        print(f"Échec du téléchargement : {exc}", file=sys.stderr)
        print("Consultez README.md ; vous pouvez télécharger manuellement depuis le même dépôt officiel.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
