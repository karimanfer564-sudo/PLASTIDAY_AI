"""Contrat JSON commun à l'API, à sa documentation et aux tests."""
from typing import Literal

from pydantic import BaseModel, Field


class Detection(BaseModel):
    class_id: int = Field(ge=0)
    class_name: str
    confidence: float = Field(ge=0, le=1, allow_inf_nan=False)
    box_xyxy: tuple[float, float, float, float]


class Decision(BaseModel):
    # Cette version ne délivre jamais une certification de conformité.
    verdict: Literal["unavailable"] = "unavailable"
    message: str = "Verdict de conformité indisponible — modèle ou règles d'inspection à valider."
    signal: Literal["not_configured", "defect_detected", "no_target_detection"] = "not_configured"
    signal_message: str = "Aucune règle de signalement de défaut n'est active."
    matched_classes: list[str] = Field(default_factory=list)
    rule_version: str | None = None


class HealthResponse(BaseModel):
    backend: Literal["online"] = "online"
    model_loaded: bool
    model: str | None
    model_kind: Literal["general", "custom", "unavailable"]
    model_sha256: str | None
    classes: dict[int, str]
    warnings: list[str]
    diagnostic: str | None
    rule_active: bool
    max_upload_bytes: int
    max_pixels: int
    allowed_formats: list[str]


class InspectionResponse(BaseModel):
    inspection_id: str
    created_at: str
    filename: str
    image_width: int
    image_height: int
    model: str
    model_kind: Literal["general", "custom"]
    model_sha256: str
    confidence_threshold: float
    detection_count: int
    detections: list[Detection]
    annotated_image: str = Field(description="Image JPEG annotée, URL data:image/jpeg;base64,...")
    processing_ms: float = Field(description="Temps local de prédiction, extraction et annotation ; hors transfert.")
    decision: Decision
    warnings: list[str]
