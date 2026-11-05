import base64
import io

import pytest
from PIL import Image

from conftest import FakeDetector, image_bytes
from image_io import MAX_UPLOAD_BYTES


@pytest.mark.parametrize("fmt", ["PNG", "JPEG", "WEBP"])
def test_valid_image_and_real_response_contract(setup_client, fmt):
    client, service, model = setup_client()
    with client:
        response = client.post("/api/inspect", files={"file": ("sample." + fmt.lower(), image_bytes(fmt), "application/octet-stream")}, data={"confidence": "0.45"})
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["detection_count"] == 1
        assert result["detections"][0]["confidence"] == 0.8123
        assert result["detections"][0]["class_name"] == "objet_test"
        assert result["detections"][0]["box_xyxy"] == [5.0, 6.0, 45.0, 50.0]
        assert (result["image_width"], result["image_height"]) == (100, 70)
        assert result["decision"]["verdict"] == "unavailable"
        annotated = Image.open(io.BytesIO(base64.b64decode(result["annotated_image"].split(",", 1)[1])))
        assert annotated.size == (100, 70)
        assert result["model_sha256"] == service.sha256
        assert result["processing_ms"] >= 0
        assert response.headers["cache-control"] == "no-store"
        # OpenCV fournit réellement du BGR ; le rouge source devient [0,0,255].
        assert model.last_kwargs["source"][0, 0, 2] > 240
        assert model.last_kwargs["source"][0, 0, 0] < 10
        assert model.last_kwargs["save"] is False


def test_no_detection_never_means_conformity(setup_client):
    client, _, _ = setup_client(FakeDetector(empty=True))
    with client:
        result = client.post("/api/inspect", files={"file": ("empty.png", image_bytes())}).json()
        assert result["detection_count"] == 0
        assert result["detections"] == []
        assert result["decision"]["verdict"] == "unavailable"


@pytest.mark.parametrize("data", [b"", b"fake image", b"\x89PNG\r\n\x1a\ntruncated"])
def test_empty_invalid_and_corrupt_upload(setup_client, data):
    client, _, _ = setup_client()
    with client:
        response = client.post("/api/inspect", files={"file": ("image.png", data, "image/png")})
        assert response.status_code == 400
        assert "detections" not in response.json()


def test_unsupported_content_despite_jpg_name(setup_client):
    client, _, _ = setup_client()
    with client:
        response = client.post("/api/inspect", files={"file": ("fake.jpg", image_bytes("GIF"), "image/jpeg")})
        assert response.status_code == 415


def test_file_size_limit(setup_client):
    client, _, _ = setup_client()
    with client:
        response = client.post("/api/inspect", files={"file": ("large.png", b"x" * (MAX_UPLOAD_BYTES + 1))})
        assert response.status_code == 413


def test_body_limit_without_content_length(setup_client):
    client, _, _ = setup_client()
    with client:
        chunks = (b"x" * (1024 * 1024) for _ in range(14))
        response = client.post("/api/inspect", content=chunks, headers={"Content-Type": "multipart/form-data; boundary=test"})
        assert response.status_code == 413


def test_body_limit_from_content_length(setup_client):
    client, _, _ = setup_client()
    with client:
        response = client.post("/api/inspect", content=b"x", headers={"Content-Length": str(20 * 1024 * 1024)})
        assert response.status_code == 413


def test_missing_model_keeps_ui_and_health_available(setup_client):
    client, _, _ = setup_client(with_weights=False)
    with client:
        assert client.get("/").status_code == 200
        assert client.get("/static/app.js").status_code == 200
        assert client.get("/docs").status_code == 200
        assert client.get("/api/health").json()["model_loaded"] is False
        assert client.post("/api/inspect", files={"file": ("a.png", image_bytes())}).status_code == 503


def test_model_loading_error_is_visible(setup_client):
    def fail(path):
        raise ValueError("Erreur détaillée réservée au terminal")
    client, _, _ = setup_client(loader=fail)
    with client:
        result = client.get("/api/health").json()
        assert result["model_loaded"] is False
        assert result["warnings"]
        assert "Erreur détaillée" not in str(result)
        assert client.post("/api/inspect", files={"file": ("a.png", image_bytes())}).status_code == 503


def test_inference_failure_never_returns_success(setup_client):
    client, _, _ = setup_client(FakeDetector(fail=True))
    with client:
        response = client.post("/api/inspect", files={"file": ("a.png", image_bytes())})
        assert response.status_code == 500
        assert "confidentiel" not in response.text
        assert "detections" not in response.json()


@pytest.mark.parametrize("confidence", ["0", "1", "-1", "NaN", "inf", "abc"])
def test_invalid_confidence(setup_client, confidence):
    client, _, _ = setup_client()
    with client:
        response = client.post("/api/inspect", files={"file": ("a.png", image_bytes())}, data={"confidence": confidence})
        assert response.status_code == 422


def test_required_file_and_openapi(setup_client):
    client, _, _ = setup_client()
    with client:
        assert client.post("/api/inspect").status_code == 422
        spec = client.get("/openapi.json").json()
        assert "/api/inspect" in spec["paths"]
        assert "InspectionResponse" in spec["components"]["schemas"]


def test_busy_model_returns_retryable_error(setup_client):
    client, service, _ = setup_client()
    with client:
        with service.lock:
            response = client.post("/api/inspect", files={"file": ("a.png", image_bytes())})
        assert response.status_code == 429
        assert "retry-after" in response.headers


def test_filename_is_not_a_filesystem_path(setup_client):
    client, _, _ = setup_client()
    with client:
        response = client.post("/api/inspect", files={"file": ("../../secret.png", image_bytes())})
        assert response.json()["filename"] == "secret.png"


def test_untrusted_host_rejected(setup_client):
    client, _, _ = setup_client()
    with client:
        assert client.get("/api/health", headers={"Host": "unexpected.example"}).status_code == 400
