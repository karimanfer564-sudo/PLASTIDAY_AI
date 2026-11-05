"""Validation du contenu réel d'une image et conversion en RGB."""
import io
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError

MAX_UPLOAD_BYTES = 12 * 1024 * 1024
MAX_PIXELS = 20_000_000
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
Image.MAX_IMAGE_PIXELS = MAX_PIXELS


class ImageValidationError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def safe_filename(value: str | None) -> str:
    """Nom d'affichage seulement ; ce nom ne devient jamais un chemin disque."""
    basename = (value or "image").replace("\\", "/").rsplit("/", 1)[-1]
    return "".join(c for c in basename if c.isprintable())[:160] or "image"


def decode_image(data: bytes) -> Image.Image:
    if not data:
        raise ImageValidationError(400, "empty_image", "Le fichier est vide.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise ImageValidationError(413, "file_too_large", "L'image dépasse la limite de 12 Mio.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as source:
                if source.format not in ALLOWED_FORMATS:
                    raise ImageValidationError(415, "unsupported_image", "Formats acceptés : JPEG, PNG et WEBP.")
                if source.width * source.height > MAX_PIXELS:
                    raise ImageValidationError(413, "too_many_pixels", "L'image dépasse 20 mégapixels. Réduisez ses dimensions.")
                if getattr(source, "n_frames", 1) != 1:
                    raise ImageValidationError(415, "animated_image", "Choisissez une image fixe, sans animation.")
                source.verify()
            # verify() invalide le décodeur : on ouvre une seconde fois les mêmes octets.
            with Image.open(io.BytesIO(data)) as source:
                source.load()
                oriented = ImageOps.exif_transpose(source)
                if "A" in oriented.getbands() or "transparency" in oriented.info:
                    rgba = oriented.convert("RGBA")
                    rgb = Image.new("RGB", rgba.size, "white")
                    rgb.paste(rgba, mask=rgba.getchannel("A"))
                else:
                    rgb = oriented.convert("RGB")
                rgb.info.clear()  # L'image annotée n'embarque pas les métadonnées EXIF.
                return rgb.copy()
    except ImageValidationError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ImageValidationError(413, "too_many_pixels", "L'image est trop grande pour être décodée en sécurité.") from exc
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError) as exc:
        raise ImageValidationError(400, "invalid_image", "Le contenu n'est pas une image valide ou le fichier est corrompu.") from exc
