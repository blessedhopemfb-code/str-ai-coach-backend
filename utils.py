"""Small helper utilities: image validation and sizing checks."""

from io import BytesIO
from PIL import Image, UnidentifiedImageError

ALLOWED_CONTENT_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}


class InvalidImageError(Exception):
    """Raised when an uploaded file isn't a readable image we accept."""


def validate_image(image_bytes: bytes, content_type: str | None) -> str:
    """
    Validates that the uploaded bytes are a real, openable image of an
    allowed type. Returns a normalized mime type string to use for the
    base64 data URL (e.g. "image/png").

    Raises InvalidImageError with a human-readable message on failure.
    """
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise InvalidImageError(
            f"Unsupported file type '{content_type}'. Please upload a PNG, JPEG, or WEBP image."
        )

    try:
        img = Image.open(BytesIO(image_bytes))
        img.verify()  # raises if the file is corrupt / not actually an image
    except (UnidentifiedImageError, OSError):
        raise InvalidImageError(
            "That file couldn't be read as an image. Please upload a valid chart screenshot."
        )

    # Normalize jpg -> jpeg for the data URL mime type
    normalized = content_type.lower()
    if normalized == "image/jpg":
        normalized = "image/jpeg"
    return normalized


def check_size(image_bytes: bytes, max_mb: int) -> None:
    """Raises InvalidImageError if the image exceeds the configured size limit."""
    size_mb = len(image_bytes) / (1024 * 1024)
    if size_mb > max_mb:
        raise InvalidImageError(
            f"File is too large ({size_mb:.1f}MB). Max allowed size is {max_mb}MB."
        )
