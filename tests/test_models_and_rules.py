import json

from conftest import FakeDetector
from model_service import ModelService, file_sha256
from rules import RuleConfig, evaluate_rule, load_rule
from schemas import Detection


def test_custom_priority_and_actual_class_names(tmp_path):
    (tmp_path / "models").mkdir()
    (tmp_path / "models/best.pt").write_bytes(b"test-only")
    (tmp_path / "yolov8n.pt").write_bytes(b"test-only")
    calls = []
    def load(path):
        calls.append(path.name)
        model = FakeDetector()
        model.names = {4: "classe_personnalisee_test"}
        return model
    service = ModelService(tmp_path, load)
    service.load()
    assert calls == ["best.pt"]
    assert service.kind == "custom"
    assert service.names == {4: "classe_personnalisee_test"}


def test_bad_custom_weights_fall_back_with_warning(tmp_path):
    (tmp_path / "models").mkdir()
    (tmp_path / "models/best.pt").write_bytes(b"test-only")
    (tmp_path / "yolov8n.pt").write_bytes(b"test-only")
    def load(path):
        if path.name == "best.pt":
            raise ValueError("test failure")
        return FakeDetector()
    service = ModelService(tmp_path, load)
    service.load()
    assert service.kind == "general"
    assert any("best.pt" in message for message in service.warnings)


def test_incompatible_task_is_rejected(tmp_path):
    (tmp_path / "yolov8n.pt").write_bytes(b"test-only")
    model = FakeDetector()
    model.task = "classify"
    service = ModelService(tmp_path, lambda path: model)
    service.load()
    assert not service.ready


def test_configured_rule_reports_signal_but_never_ok():
    rule = RuleConfig(enabled=True, defect_classes=["defaut_test"], minimum_confidence=0.6)
    detection = Detection(class_id=0, class_name="defaut_test", confidence=0.8, box_xyxy=(1, 2, 10, 20))
    alert = evaluate_rule(rule, [detection], 0.45)
    assert alert.signal == "defect_detected"
    assert alert.verdict == "unavailable"
    absent = evaluate_rule(rule, [], 0.9)
    assert absent.signal == "no_target_detection"
    assert "masquer" in absent.signal_message
    assert absent.verdict == "unavailable"


def test_rule_bound_to_hash_classes_and_custom_model(tmp_path):
    path = tmp_path / "rules.json"
    config = {"enabled": True, "model_sha256": "abc", "defect_classes": ["defaut_test"],
              "minimum_confidence": 0.6, "validation_reference": "TEST LOGIC ONLY", "rule_version": "test-1"}
    path.write_text(json.dumps(config))
    names = {0: "defaut_test"}
    rule, warning = load_rule(path, names, "custom", "abc")
    assert rule is not None and warning is None
    for test_names, kind, digest in [(names, "general", "abc"), (names, "custom", "wrong"), ({0: "autre"}, "custom", "abc")]:
        rule, warning = load_rule(path, test_names, kind, digest)
        assert rule is None and warning


def test_invalid_json_rules_are_disabled(tmp_path):
    path = tmp_path / "rules.json"
    path.write_text("not JSON")
    assert load_rule(path, {}, "custom", "abc")[0] is None


def test_hash_changes_when_weights_change(tmp_path):
    path = tmp_path / "weights.pt"
    path.write_bytes(b"first")
    first = file_sha256(path)
    path.write_bytes(b"second")
    assert first != file_sha256(path)
