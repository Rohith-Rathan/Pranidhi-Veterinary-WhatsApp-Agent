"""Photo validation and private storage (FR-028 to FR-033).

Validation checks the declared type, the real file signature (magic bytes),
size, that the upload is complete and that the image actually decodes.
Storage is a private S3 bucket in deployment, or a non-served local folder
for development. Objects are never publicly readable.
"""
from __future__ import annotations

import asyncio
import io
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, UnidentifiedImageError

ALLOWED = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}


class ImageValidationError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@dataclass
class ValidImage:
    content_type: str
    extension: str
    width: int
    height: int
    size: int


def sniff_type(data: bytes) -> str | None:
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def validate_image(data: bytes, declared_type: str | None, max_bytes: int) -> ValidImage:
    if not data:
        raise ImageValidationError("empty", "The upload was empty or incomplete.")
    if len(data) > max_bytes:
        raise ImageValidationError("too_large", f"The photo is larger than {max_bytes // (1024 * 1024)} MB.")
    real = sniff_type(data)
    if real is None:
        raise ImageValidationError("unsupported_type", "Only JPG, PNG and WEBP photos are supported.")
    if declared_type and declared_type.lower() in ("image/jpg", "image/pjpeg"):
        declared_type = "image/jpeg"
    if declared_type and declared_type.lower() not in ALLOWED and declared_type != "application/octet-stream":
        raise ImageValidationError("unsupported_type", "Only JPG, PNG and WEBP photos are supported.")
    try:
        with Image.open(io.BytesIO(data)) as img:
            img.verify()  # detects truncated / corrupt files
        with Image.open(io.BytesIO(data)) as img:
            img.load()
            width, height = img.size
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise ImageValidationError("corrupt", "The photo could not be opened. It may be damaged or incomplete.") from exc
    if width < 16 or height < 16:
        raise ImageValidationError("too_small", "The photo is too small to view.")
    return ValidImage(real, ALLOWED[real], width, height, len(data))


class LocalPrivateStorage:
    kind = "local"

    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)

    async def get(self, key: str) -> bytes:
        return await asyncio.to_thread(self._path(key).read_bytes)

    def _path(self, key: str) -> Path:
        path = (self.root / key).resolve()
        if self.root.resolve() not in path.parents:
            raise ValueError("Invalid storage key")
        return path


class S3PrivateStorage:
    kind = "s3"

    def __init__(self, bucket: str, region: str):
        import boto3

        self.bucket = bucket
        self.client = boto3.client("s3", region_name=region)

    async def put(self, key: str, data: bytes, content_type: str) -> None:
        await asyncio.to_thread(
            self.client.put_object,
            Bucket=self.bucket, Key=key, Body=data, ContentType=content_type,
            ServerSideEncryption="AES256",  # objects are private by default; no public ACL
        )

    async def get(self, key: str) -> bytes:
        obj = await asyncio.to_thread(self.client.get_object, Bucket=self.bucket, Key=key)
        return await asyncio.to_thread(obj["Body"].read)
