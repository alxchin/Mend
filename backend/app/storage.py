import uuid
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.config import settings


def _s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url or None,
        region_name=settings.s3_region,
        aws_access_key_id=settings.s3_access_key_id,
        aws_secret_access_key=settings.s3_secret_access_key,
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            # Newer boto3 adds checksum headers some S3-compatible providers reject.
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )


def _use_s3() -> bool:
    return bool(settings.s3_bucket)


def save_bytes(data: bytes, suffix: str = "", prefix: str = "") -> str:
    """Store data and return an opaque location string to keep in the DB
    (an object key in S3 mode, a file path in local-disk mode)."""
    name = f"{prefix}{uuid.uuid4().hex}{suffix}"
    return save_named(name, data)


def save_named(name: str, data: bytes) -> str:
    if _use_s3():
        _s3_client().put_object(Bucket=settings.s3_bucket, Key=name, Body=data)
        return name
    storage_dir = Path(settings.storage_dir)
    storage_dir.mkdir(parents=True, exist_ok=True)
    path = storage_dir / name
    path.write_bytes(data)
    return str(path)


def load_bytes(location: str) -> bytes:
    """Raises FileNotFoundError if the stored object is missing."""
    # Rows created before S3 was configured still hold local paths that
    # exist on disk; anything else in S3 mode is an object key.
    if _use_s3() and not Path(location).exists():
        try:
            response = _s3_client().get_object(Bucket=settings.s3_bucket, Key=location)
        except ClientError as exc:
            # Some providers (Supabase) return an empty error code, so the
            # HTTP status is the reliable signal for "object doesn't exist".
            status = exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
            if status == 404 or exc.response.get("Error", {}).get("Code") in ("NoSuchKey", "404"):
                raise FileNotFoundError(location) from exc
            raise
        return response["Body"].read()
    return Path(location).read_bytes()


def exists(location: str) -> bool:
    try:
        load_bytes(location)
    except FileNotFoundError:
        return False
    return True
