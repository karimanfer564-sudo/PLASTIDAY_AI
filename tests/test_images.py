import io

import pytest
from PIL import Image

from conftest import image_bytes
from image_io import ImageValidationError, decode_image, safe_filename


def test_exif_orientation_and_metadata_removal():
    buf = io.BytesIO()
    source = Image.new("RGB", (100, 50), "blue")
    exif = Image.Exif()
    exif[274] = 6
    source.save(buf, format="JPEG", exif=exif)
    output = decode_image(buf.getvalue())
    assert output.size == (50, 100)
    assert not output.getexif()


def test_transparency_composited_on_white():
    buf = io.BytesIO()
    Image.new("RGBA", (30, 30), (0, 0, 0, 0)).save(buf, "PNG")
    output = decode_image(buf.getvalue())
    assert output.mode == "RGB"
    assert output.getpixel((0, 0)) == (255, 255, 255)


def test_small_compressed_file_with_too_many_pixels():
    with pytest.raises(ImageValidationError) as exc:
        decode_image(image_bytes(size=(5000, 4100)))
    assert exc.value.status == 413


def test_animated_webp_rejected():
    buf = io.BytesIO()
    a, b = Image.new("RGB", (50, 50), "red"), Image.new("RGB", (50, 50), "blue")
    a.save(buf, "WEBP", save_all=True, append_images=[b], duration=100, loop=0)
    with pytest.raises(ImageValidationError) as exc:
        decode_image(buf.getvalue())
    assert exc.value.status == 415


def test_windows_filename_cleanup():
    assert safe_filename("C:\\fakepath\\image.png") == "image.png"
    assert safe_filename(None) == "image"
