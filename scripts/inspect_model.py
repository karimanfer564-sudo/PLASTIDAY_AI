"""Montre les classes réellement enregistrées dans le modèle sélectionné."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model_service import ModelService


if __name__ == "__main__":
    service = ModelService(ROOT)
    service.load()
    print(json.dumps({"loaded": service.ready, "model": service.model_id,
                      "kind": service.kind, "sha256": service.sha256,
                      "classes": service.names, "warnings": service.warnings,
                      "diagnostic": service.diagnostic}, indent=2, ensure_ascii=False))
    raise SystemExit(0 if service.ready else 1)
