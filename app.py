"""PLASTIDAY : interface locale et API d'inspection, sans base de données."""
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

from image_io import ALLOWED_FORMATS, MAX_PIXELS, MAX_UPLOAD_BYTES, ImageValidationError, decode_image, safe_filename
from model_service import ModelBusy, ModelService, ModelUnavailable
from schemas import HealthResponse, InspectionResponse

BASE_DIR = Path(__file__).resolve().parent
logger = logging.getLogger(__name__)


class UploadLimitMiddleware:
    """Borne le corps AVANT le parseur multipart, y compris en transfert chunked.

    Le tampon total est limité à 12 Mio + 64 Kio d'enveloppe multipart.
    L'endpoint vérifie ensuite la taille exacte du fichier.
    """
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] != "/api/inspect" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        limit = MAX_UPLOAD_BYTES + 65536
        headers = dict(scope.get("headers", []))
        try:
            declared = int(headers.get(b"content-length", b"0"))
            if declared < 0:
                raise ValueError()
        except ValueError:
            return await JSONResponse({"detail": "Taille de requête invalide."}, status_code=400)(scope, receive, send)
        if declared > limit:
            return await self.reject(scope, receive, send)
        chunks, total = [], 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            total += len(chunk)
            if total > limit:
                return await self.reject(scope, receive, send)
            chunks.append(chunk)
            if not message.get("more_body", False):
                break
        body = b"".join(chunks)
        delivered = False

        async def replay():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": body, "more_body": False}

        await self.app(scope, replay, send)

    @staticmethod
    async def reject(scope, receive, send):
        response = JSONResponse({"detail": "La requête est trop volumineuse. Limite par image : 12 Mio.", "code": "request_too_large"}, status_code=413)
        await response(scope, receive, send)


def create_app(service: ModelService | None = None) -> FastAPI:
    inspector = service or ModelService(BASE_DIR)

    @asynccontextmanager
    async def lifespan(application):
        await run_in_threadpool(inspector.load)
        application.state.inspector = inspector
        yield

    application = FastAPI(
        title="PLASTIDAY SARLAU — Inspection visuelle",
        description="Prototype pédagogique local. Aucun verdict automatique de conformité.",
        version="1.0.0", lifespan=lifespan,
    )
    application.state.inspector = inspector
    application.add_middleware(UploadLimitMiddleware)
    application.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]", "192.168.1.116"])

    @application.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        return JSONResponse({"detail": "Requête invalide : envoyez un fichier et un seuil numérique entre 0,05 et 0,95.", "code": "invalid_request"}, status_code=422)

    @application.exception_handler(ImageValidationError)
    async def invalid_image(request: Request, exc: ImageValidationError):
        return JSONResponse({"detail": exc.message, "code": exc.code}, status_code=exc.status)

    @application.get("/", include_in_schema=False)
    def index():
        return FileResponse(BASE_DIR / "static" / "index.html")

    @application.get("/api/health", response_model=HealthResponse, summary="État du serveur et du modèle")
    def health(response: JSONResponse):
        # HTTP 200 signifie que l'API répond ; model_loaded indique la disponibilité IA.
        response.headers["Cache-Control"] = "no-store"
        return HealthResponse(model_loaded=inspector.ready, model=inspector.model_id,
                              model_kind=inspector.kind, model_sha256=inspector.sha256,
                              classes=inspector.names, warnings=inspector.warnings,
                              diagnostic=inspector.diagnostic, rule_active=inspector.rule is not None,
                              max_upload_bytes=MAX_UPLOAD_BYTES, max_pixels=MAX_PIXELS,
                              allowed_formats=sorted(ALLOWED_FORMATS))

    @application.post("/api/inspect", response_model=InspectionResponse, summary="Analyser une image avec le modèle local",
                      responses={400: {"description": "Image vide ou corrompue"}, 413: {"description": "Image trop grande"},
                                 415: {"description": "Format non pris en charge"}, 429: {"description": "Modèle occupé"},
                                 503: {"description": "Modèle indisponible"}, 500: {"description": "Échec réel d'inférence"}})
    async def inspect_image(
        response: JSONResponse,
        file: Annotated[UploadFile, File(description="Image fixe JPEG, PNG ou WEBP ; 12 Mio et 20 MP maximum.")],
        confidence: Annotated[float, Form(ge=0.05, le=0.95, allow_inf_nan=False)] = 0.45,
    ):
        try:
            data = await file.read(MAX_UPLOAD_BYTES + 1)
            filename = safe_filename(file.filename)
        finally:
            await file.close()
        image = await run_in_threadpool(decode_image, data)
        try:
            result = await run_in_threadpool(inspector.inspect, image, confidence)
        except ModelUnavailable:
            raise HTTPException(503, detail=inspector.diagnostic or "Modèle indisponible. Consultez l'état du modèle.")
        except ModelBusy:
            raise HTTPException(429, detail="Une analyse est déjà en cours. Réessayez après sa fin.", headers={"Retry-After": "3"})
        except Exception:
            logger.exception("Échec de l'inférence")
            raise HTTPException(500, detail="L'analyse a échoué. Aucun résultat n'a été produit. Consultez le terminal puis réessayez.")
        finally:
            image.close()
        response.headers["Cache-Control"] = "no-store"
        return InspectionResponse(inspection_id=str(uuid4()), created_at=datetime.now(timezone.utc).isoformat(),
                                  filename=filename, image_width=image.width, image_height=image.height, **result)

    application.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
    return application


app = create_app()

