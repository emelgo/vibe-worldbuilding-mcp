"""Where world images live and how they are written to disk.

Images are stored in the world's centralized ``images/`` folder, under a
subfolder named after the entry's taxonomy when the source file is an entry.
"""

import base64
import binascii
from pathlib import Path

import requests

from ..config import IMAGE_EXTENSION, IMAGE_REQUEST_TIMEOUT_SECONDS

# Signatures of the image formats we accept from clients
IMAGE_SIGNATURES = {
    b"\x89PNG\r\n\x1a\n": "image/png",
    b"\xff\xd8\xff": "image/jpeg",
    b"RIFF": "image/webp",
    b"GIF8": "image/gif",
}


def find_world_root(file_path: Path) -> Path:
    """Find the world root (folder with README.md and overview/) above a path.

    Falls back to the file's parent directory if no world root is found.
    """
    current = file_path if file_path.is_dir() else file_path.parent
    while current != current.parent:
        if (current / "README.md").exists() and (current / "overview").exists():
            return current
        current = current.parent
    return file_path.parent


def extract_category_from_path(file_path: Path) -> str:
    """Return the taxonomy folder of an entry file, or "" if it is not an entry."""
    parts = file_path.parts
    if "entries" in parts:
        index = len(parts) - 1 - parts[::-1].index("entries")
        if index + 2 < len(parts) or (
            index + 1 < len(parts) and file_path.suffix == ""
        ):
            return parts[index + 1]
    return ""


def image_path_for_file(file_path: Path, image_name: str = "") -> Path:
    """Path where the image of a Markdown file (or a named image) is stored.

    Args:
        file_path: Markdown file inside the world
        image_name: Optional file stem that replaces the Markdown file's stem
    """
    images_dir = find_world_root(file_path) / "images"
    category = extract_category_from_path(file_path)
    folder = images_dir / category if category else images_dir
    return folder / f"{image_name or file_path.stem}{IMAGE_EXTENSION}"


def write_image(image_path: Path, data: bytes) -> Path:
    """Write image bytes, creating parent folders as needed."""
    image_path.parent.mkdir(parents=True, exist_ok=True)
    with open(image_path, "wb") as f:
        f.write(data)
    return image_path


def next_free_copy_path(image_path: Path) -> Path:
    """Return "<stem>-v2.png", "<stem>-v3.png"... next to an image."""
    version = 2
    while True:
        candidate = image_path.with_name(
            f"{image_path.stem}-v{version}{image_path.suffix}"
        )
        if not candidate.exists():
            return candidate
        version += 1


def detect_mime_type(data: bytes) -> str | None:
    """Return the MIME type of image bytes, or None if they are not an image."""
    for signature, mime in IMAGE_SIGNATURES.items():
        if data.startswith(signature):
            if mime == "image/webp" and data[8:12] != b"WEBP":
                continue
            return mime
    return None


def decode_base64_image(value: str) -> bytes:
    """Decode a base64 image, with or without a "data:image/...;base64," prefix."""
    if value.startswith("data:") and "," in value:
        value = value.split(",", 1)[1]
    try:
        return base64.b64decode("".join(value.split()), validate=True)
    except (binascii.Error, ValueError) as e:
        raise ValueError(f"image_base64 no es base64 válido: {e}") from e


def download_image(url: str) -> bytes:
    """Download an image from an http(s) URL."""
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("image_url debe empezar por http:// o https://")
    response = requests.get(url, timeout=IMAGE_REQUEST_TIMEOUT_SECONDS)
    if response.status_code != 200:
        raise ValueError(
            f"No se pudo descargar la imagen (HTTP {response.status_code})"
        )
    return response.content


def get_world_visual_style(file_path: Path) -> str:
    """Return the world's stored visual style (metadata/visual_style.txt) or ""."""
    try:
        style_file = find_world_root(file_path) / "metadata" / "visual_style.txt"
        if style_file.exists():
            return style_file.read_text(encoding="utf-8").strip()
    except OSError:
        pass
    return ""
