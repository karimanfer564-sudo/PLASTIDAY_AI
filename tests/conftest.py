"""Doubles de test réservés aux tests logiciels ; ils ne sont jamais servis par app.py."""
import io
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import create_app
from model_service import ModelService


class TestArray:
    __test__ = False
    def __init__(self, values):
        self.values = values
    def cpu(self):
        return self
    def tolist(self):
        return self.values


class FakeDetector:
    """Sorties synthétiques pour vérifier le transport JSON, pas la qualité de YOLO."""
    task = "detect"
    names = {0: "objet_test"}
    def __init__(self, empty=False, fail=False):
        self.empty, self.fail, self.last_kwargs = empty, fail, None
    def predict(self, **kwargs):
        self.last_kwargs = kwargs
        if self.fail:
            raise RuntimeError("Détail interne volontairement confidentiel")
        boxes = SimpleNamespace(xyxy=TestArray([] if self.empty else [[5.0, 6.0, 45.0, 50.0]]),
                                conf=TestArray([] if self.empty else [0.8123]),
                                cls=TestArray([] if self.empty else [0.0]))
        return [SimpleNamespace(boxes=boxes)]


def image_bytes(fmt="PNG", size=(100, 70), color="red"):
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.fixture
def setup_client(tmp_path):
    """Fabrique une app isolée avec un double injecté explicitement."""
    def factory(detector=None, with_weights=True, custom=False, loader=None):
        model = detector or FakeDetector()
        if with_weights:
            path = tmp_path / ("models/best.pt" if custom else "yolov8n.pt")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"TEST-ONLY: not real model weights")
        (tmp_path / "config").mkdir(exist_ok=True)
        (tmp_path / "config/inspection_rules.json").write_text(json.dumps({"enabled": False}))
        service = ModelService(tmp_path, loader=loader or (lambda path: model))
        client = TestClient(create_app(service), base_url="http://localhost")
        return client, service, model
    return factory
