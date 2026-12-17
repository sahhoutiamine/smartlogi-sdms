from pathlib import Path
from typing import BinaryIO
from uuid import uuid4

from app.core.exceptions import AppException


MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_TYPES = {
    "application/pdf": ".pdf",
    "image/jpeg": ".jpg",
    "image/png": ".png"
}


def valid_signature(content: bytes, content_type: str) -> bool:

    if content_type == "application/pdf":
        return content.startswith(b"%PDF-")

    if content_type == "image/jpeg":
        return content.startswith(b"\xff\xd8\xff")

    if content_type == "image/png":
        return content.startswith(b"\x89PNG\r\n\x1a\n")

    return False


def save_proof(
    file: BinaryIO,
    content_type: str,
    root: Path
):

    if content_type not in ALLOWED_TYPES:
        raise AppException(
            "Only PDF, JPEG and PNG files are accepted",
            415
        )

    content = file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise AppException(
            "File size cannot exceed 5 MB",
            413
        )

    if not valid_signature(content, content_type):
        raise AppException(
            "Invalid file content",
            415
        )

    extension = ALLOWED_TYPES[content_type]

    filename = f"{uuid4().hex}{extension}"

    directory = root / "proofs"

    directory.mkdir(parents=True, exist_ok=True)

    destination = directory / filename

    with destination.open("xb") as output:
        output.write(content)

    return {
        "filename": filename,
        "preuve_livraison": f"proofs/{filename}",
        "size": len(content)
    }