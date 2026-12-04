"""Image generation and editing with Qwen (Alibaba Cloud Model Studio).

Works with a Token Plan key ("sk-sp-...") or a pay-as-you-go DashScope key.
Environment variables are read on every call, so a key added to the
environment is picked up without restarting.
"""

import asyncio
import base64
import os
from dataclasses import dataclass

import requests

from ..config import (
    IMAGE_REQUEST_TIMEOUT_SECONDS,
    QWEN_DEFAULT_IMAGE_MODEL,
    QWEN_GENERATION_PATH,
    QWEN_KEY_VARS,
    QWEN_PAYG_BASE_URL,
    QWEN_TOKEN_PLAN_BASE_URL,
    QWEN_TOKEN_PLAN_KEY_PREFIX,
)

# Pixel size sent for each aspect ratio (Qwen takes "width*height")
QWEN_SIZES = {
    "1:1": "2048*2048",
    "16:9": "2688*1536",
    "9:16": "1536*2688",
    "4:3": "2368*1728",
    "3:4": "1728*2368",
}


class ImageGenerationError(Exception):
    """Raised when Qwen is not configured or a call fails."""


@dataclass
class ImageResult:
    """Bytes of a generated image and the model that made it."""

    data: bytes
    model: str


def get_qwen_key() -> str:
    """Return the configured Qwen key, or an empty string."""
    for var in QWEN_KEY_VARS:
        value = os.environ.get(var, "").strip()
        if value:
            return value
    return ""


def image_generation_configured() -> bool:
    """Whether the server can generate images by itself."""
    return bool(get_qwen_key())


def get_qwen_model() -> str:
    """Model used for images (QWEN_IMAGE_MODEL or the default)."""
    return os.environ.get("QWEN_IMAGE_MODEL", "").strip() or QWEN_DEFAULT_IMAGE_MODEL


def qwen_base_url(key: str) -> str:
    """Base URL: QWEN_BASE_URL, else the Token Plan or pay-as-you-go host."""
    override = os.environ.get("QWEN_BASE_URL", "").strip()
    if override:
        return override.rstrip("/")
    if key.startswith(QWEN_TOKEN_PLAN_KEY_PREFIX):
        return QWEN_TOKEN_PLAN_BASE_URL
    return QWEN_PAYG_BASE_URL


def describe_missing_configuration() -> str:
    """Spanish explanation of how to enable image generation."""
    return (
        "La generación de imágenes del servidor no está configurada: define "
        "DASHSCOPE_API_KEY con tu clave de Qwen (la del Token Plan, que empieza "
        "por sk-sp-, o una de pago por uso).\n"
        "Si el cliente puede generar la imagen por su cuenta, guárdala con la "
        "herramienta 'save_image_for_entry'."
    )


async def generate_image(prompt: str, aspect_ratio: str = "1:1") -> ImageResult:
    """Generate an image from an English prompt.

    Raises:
        ImageGenerationError: If no key is configured or the call fails
    """
    return await asyncio.to_thread(_call_qwen, prompt, aspect_ratio, None)


async def edit_image(
    image: bytes, mime_type: str, instruction: str, aspect_ratio: str | None = None
) -> ImageResult:
    """Make a new version of an image following an English instruction.

    Raises:
        ImageGenerationError: If no key is configured or the call fails
    """
    return await asyncio.to_thread(
        _call_qwen, instruction, aspect_ratio, (image, mime_type)
    )


def _call_qwen(
    prompt: str, aspect_ratio: str | None, source: tuple[bytes, str] | None
) -> ImageResult:
    key = get_qwen_key()
    if not key:
        raise ImageGenerationError(describe_missing_configuration())
    model = get_qwen_model()

    content: list[dict] = []
    if source:
        data, mime = source
        encoded = base64.b64encode(data).decode("ascii")
        content.append({"image": f"data:{mime};base64,{encoded}"})
    content.append({"text": prompt})

    parameters: dict = {"n": 1, "watermark": False}
    if aspect_ratio in QWEN_SIZES:
        parameters["size"] = QWEN_SIZES[aspect_ratio]

    try:
        response = requests.post(
            qwen_base_url(key) + QWEN_GENERATION_PATH,
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "input": {"messages": [{"role": "user", "content": content}]},
                "parameters": parameters,
            },
            timeout=IMAGE_REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException as e:
        raise ImageGenerationError(f"No se pudo conectar con Qwen: {e}") from e

    if response.status_code != 200:
        raise ImageGenerationError(
            f"Qwen devolvió HTTP {response.status_code}: {response.text[:500]}"
        )
    try:
        result = response.json()
        parts = result["output"]["choices"][0]["message"]["content"]
        url = next(part["image"] for part in parts if part.get("image"))
    except (ValueError, KeyError, IndexError, TypeError, StopIteration) as e:
        raise ImageGenerationError(
            f"Qwen no devolvió ninguna imagen: {response.text[:500]}"
        ) from e

    # The image URL expires after 24 hours, so download it right away
    try:
        download = requests.get(url, timeout=IMAGE_REQUEST_TIMEOUT_SECONDS)
    except requests.RequestException as e:
        raise ImageGenerationError(
            f"No se pudo descargar la imagen de Qwen: {e}"
        ) from e
    if download.status_code != 200:
        raise ImageGenerationError(
            f"No se pudo descargar la imagen de Qwen (HTTP {download.status_code})"
        )
    return ImageResult(data=download.content, model=model)
