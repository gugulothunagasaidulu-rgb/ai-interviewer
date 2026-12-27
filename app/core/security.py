import re
import uuid
from pathlib import Path


def safe_filename(filename: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(filename).name)
    return f"{uuid.uuid4().hex}_{name}"[-180:]


def validate_display_name(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Name is required")
    if len(value) > 100:
        raise ValueError("Name must be 100 characters or fewer")
    return value
