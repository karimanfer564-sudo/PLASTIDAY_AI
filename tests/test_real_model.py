"""Vraies inférences, activées uniquement avec PLASTIDAY_REAL_TESTS=1.

Aucun double de modèle ici. Ces tests sont des essais de détection générale,
pas une validation industrielle. Aucun fichier n'est téléchargé par les tests.
"""
import io
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import BASE_DIR, create_app
from model_service import ModelService

pytestmark = [pytest.mark.integration,
              pytest.mark.skipif(os.environ.get("PLASTIDAY_REAL_TESTS") != "1", reason="Définir PLASTIDAY_REAL_TESTS=1 pour utiliser de vrais poids locaux.")]


@pytest.fixture(scope="module")
def real_client():
    if not (BASE_DIR / "yolov8n.pt").is_file():
        pytest.skip("Poids généraux absents. Aucun téléchargement automatique.")
    if (BASE_DIR / "models/best.pt").exists():
        pytest.skip("Un modèle personnalisé est présent. Prévoir un protocole avec ses propres données.")
    service = ModelService(BASE_DIR)
    with TestClient(create_app(service), base_url="http://localhost") as client:
        assert service.ready, service.diagnostic
        yield client


def test_real_objects_detected(real_client):
    import ultralytics
    example = Path(ultralytics.__file__).resolve().parent / "assets/bus.jpg"
    if not example.is_file():
        pytest.skip("Image d'exemple Ultralytics non installée.")
    response = real_client.post("/api/inspect", files={"file": ("bus.jpg", example.read_bytes(), "image/jpeg")})
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["detection_count"] > 0
    assert any(d["class_name"] == "bus" for d in result["detections"])
    assert all(0 <= d["confidence"] <= 1 for d in result["detections"])
    assert result["decision"]["verdict"] == "unavailable"


def test_real_blank_image_no_conformity(real_client):
    buf = io.BytesIO()
    Image.new("RGB", (640, 480), "white").save(buf, "PNG")
    response = real_client.post("/api/inspect", files={"file": ("blank.png", buf.getvalue())}, data={"confidence": "0.95"})
    assert response.status_code == 200, response.text
    assert response.json()["detection_count"] == 0
    assert response.json()["decision"]["verdict"] == "unavailable"
