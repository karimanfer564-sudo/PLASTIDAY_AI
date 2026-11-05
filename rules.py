"""Signalement configurable ; absence de signal ≠ conformité du produit."""
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from schemas import Decision, Detection


class RuleConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    enabled: bool = False
    model_sha256: str = ""
    defect_classes: list[str] = Field(default_factory=list)
    minimum_confidence: float = Field(default=0.60, ge=0.05, le=0.95, allow_inf_nan=False)
    validation_reference: str = ""
    rule_version: str = ""


def load_rule(path: Path, names: dict[int, str], kind: str, digest: str) -> tuple[RuleConfig | None, str | None]:
    if not path.is_file():
        return None, "Fichier de règles absent : conformité indisponible."
    try:
        config = RuleConfig.model_validate(json.loads(path.read_text(encoding="utf-8-sig")))
        if not config.enabled:
            return None, None
        if kind != "custom":
            raise ValueError("Une règle de défaut exige un modèle personnalisé.")
        if config.model_sha256 != digest:
            raise ValueError("L'empreinte du modèle ne correspond pas à la règle.")
        if not config.validation_reference.strip() or not config.rule_version.strip():
            raise ValueError("Renseignez la référence de validation et la version de la règle.")
        if not config.defect_classes or len(set(config.defect_classes)) != len(config.defect_classes):
            raise ValueError("Indiquez au moins une classe exacte, sans doublon.")
        if not set(config.defect_classes).issubset(set(names.values())):
            raise ValueError("Une classe de la règle n'existe pas dans ce modèle.")
        return config, None
    except (OSError, ValueError, ValidationError) as exc:
        # Pas de chemin arbitraire ni d'exception brute dans l'API.
        detail = str(exc) if type(exc) is ValueError else "Format JSON ou valeurs invalides."
        return None, f"Règle désactivée : {detail}"


def evaluate_rule(rule: RuleConfig | None, detections: list[Detection], requested_threshold: float) -> Decision:
    if rule is None:
        return Decision()
    matches = sorted({d.class_name for d in detections
                      if d.class_name in rule.defect_classes and d.confidence >= rule.minimum_confidence})
    if matches:
        return Decision(signal="defect_detected", matched_classes=matches, rule_version=rule.rule_version,
                        signal_message="Défaut potentiel signalé par la règle ; examen humain requis.")
    suffix = " Le seuil choisi est supérieur au seuil de la règle et peut masquer des signaux." if requested_threshold > rule.minimum_confidence else ""
    return Decision(signal="no_target_detection", rule_version=rule.rule_version,
                    signal_message="Aucun défaut ciblé signalé à ce seuil. Cela ne prouve pas la conformité." + suffix)
