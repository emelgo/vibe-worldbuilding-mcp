#!/usr/bin/env python3
"""Tests for image generation with Qwen and the image file tools.

Qwen's HTTP API is mocked, so these tests need no key or network.

Usage:
    python -m pytest tests/test_images.py
"""

import asyncio
import base64
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from vibe_worldbuilding.config import QWEN_PAYG_BASE_URL, QWEN_TOKEN_PLAN_BASE_URL
from vibe_worldbuilding.tools.images import handle_image_tool
from vibe_worldbuilding.utils import qwen_images
from vibe_worldbuilding.utils.image_storage import extract_category_from_path

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
PNG_EDITED = b"\x89PNG\r\n\x1a\n" + b"\x01" * 32


class FakeResponse:
    def __init__(self, status_code=200, json_data=None, content=b"", text=""):
        self.status_code = status_code
        self._json = json_data
        self.content = content
        self.text = text or str(json_data)

    def json(self):
        if self._json is None:
            raise ValueError("no json")
        return self._json


def qwen_ok(url="https://example.com/out.png"):
    return FakeResponse(
        json_data={"output": {"choices": [{"message": {"content": [{"image": url}]}}]}}
    )


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for var in (
        "DASHSCOPE_API_KEY",
        "QWEN_API_KEY",
        "QWEN_BASE_URL",
        "QWEN_IMAGE_MODEL",
    ):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def world(tmp_path):
    root = tmp_path / "mundo"
    (root / "overview").mkdir(parents=True)
    (root / "README.md").write_text("# Mundo", encoding="utf-8")
    (root / "overview" / "world-overview.md").write_text(
        "# Mundo\n\nUn mundo.", encoding="utf-8"
    )
    entry = root / "entries" / "lugares" / "torre-gris.md"
    entry.parent.mkdir(parents=True)
    entry.write_text(
        "---\nimage_prompt: A grey tower in the fog\n---\n# Torre Gris\n\nUna torre.",
        encoding="utf-8",
    )
    return root


def run(name, arguments):
    return asyncio.run(handle_image_tool(name, arguments))[0].text


def test_base_url_depends_on_key(monkeypatch):
    assert qwen_images.qwen_base_url("sk-sp-abc") == QWEN_TOKEN_PLAN_BASE_URL
    assert qwen_images.qwen_base_url("sk-abc") == QWEN_PAYG_BASE_URL
    monkeypatch.setenv("QWEN_BASE_URL", "https://otro.example.com/api/v1/")
    assert qwen_images.qwen_base_url("sk-sp-abc") == "https://otro.example.com/api/v1"


def test_category_from_path_works_with_any_separator():
    assert (
        extract_category_from_path(Path("m") / "entries" / "lugares" / "x.md")
        == "lugares"
    )
    assert (
        extract_category_from_path(Path("m") / "overview" / "world-overview.md") == ""
    )


def test_generate_without_key_explains_configuration(world):
    text = run(
        "generate_image_from_markdown_file",
        {"filepath": str(world / "entries/lugares/torre-gris.md")},
    )
    assert "DASHSCOPE_API_KEY" in text
    assert "save_image_for_entry" in text


def test_generate_with_token_plan(monkeypatch, world):
    monkeypatch.setenv("DASHSCOPE_API_KEY", "sk-sp-test")
    with (
        mock.patch.object(qwen_images.requests, "post", return_value=qwen_ok()) as post,
        mock.patch.object(
            qwen_images.requests, "get", return_value=FakeResponse(content=PNG)
        ),
    ):
        text = run(
            "generate_image_from_markdown_file",
            {
                "filepath": str(world / "entries/lugares/torre-gris.md"),
                "aspect_ratio": "16:9",
            },
        )

    assert "Imagen generada correctamente" in text
    assert (world / "images" / "lugares" / "torre-gris.png").read_bytes() == PNG
    url = post.call_args.args[0]
    assert url.startswith(QWEN_TOKEN_PLAN_BASE_URL)
    payload = post.call_args.kwargs["json"]
    assert payload["model"] == "qwen-image-3.0-pro"
    assert payload["parameters"]["size"] == "2688*1536"
    assert payload["input"]["messages"][0]["content"] == [
        {"text": "A grey tower in the fog"}
    ]
    assert post.call_args.kwargs["headers"]["Authorization"] == "Bearer sk-sp-test"


def test_generate_reports_api_error(monkeypatch, world):
    monkeypatch.setenv("DASHSCOPE_API_KEY", "sk-sp-test")
    error = FakeResponse(status_code=401, text='{"code":"InvalidApiKey"}')
    with mock.patch.object(qwen_images.requests, "post", return_value=error):
        text = run(
            "generate_image_from_markdown_file",
            {"filepath": str(world / "entries/lugares/torre-gris.md")},
        )
    assert "HTTP 401" in text and "InvalidApiKey" in text


def test_save_image_from_base64(world):
    encoded = "data:image/png;base64," + base64.b64encode(PNG).decode()
    text = run(
        "save_image_for_entry",
        {
            "filepath": str(world / "entries/lugares/torre-gris.md"),
            "image_base64": encoded,
        },
    )
    assert "Imagen guardada correctamente" in text
    assert (world / "images" / "lugares" / "torre-gris.png").read_bytes() == PNG


def test_save_image_from_path_with_overview_name(world, tmp_path):
    source = tmp_path / "cliente.png"
    source.write_bytes(PNG)
    text = run(
        "save_image_for_entry",
        {
            "filepath": str(world / "overview/world-overview.md"),
            "image_path": str(source),
            "image_name": "world-overview-header",
        },
    )
    assert "Imagen guardada correctamente" in text
    assert (world / "images" / "world-overview-header.png").read_bytes() == PNG


def test_save_image_rejects_bad_input(world, tmp_path):
    entry = str(world / "entries/lugares/torre-gris.md")
    assert "exactamente una" in run("save_image_for_entry", {"filepath": entry})
    not_image = base64.b64encode(b"hola").decode()
    assert "no son una imagen" in run(
        "save_image_for_entry", {"filepath": entry, "image_base64": not_image}
    )
    encoded = base64.b64encode(PNG).decode()
    assert "sin carpetas" in run(
        "save_image_for_entry",
        {"filepath": entry, "image_base64": encoded, "image_name": "../x"},
    )


def test_edit_image_saves_copy(monkeypatch, world):
    monkeypatch.setenv("DASHSCOPE_API_KEY", "sk-sp-test")
    original = world / "images" / "lugares" / "torre-gris.png"
    original.parent.mkdir(parents=True)
    original.write_bytes(PNG)

    with (
        mock.patch.object(qwen_images.requests, "post", return_value=qwen_ok()) as post,
        mock.patch.object(
            qwen_images.requests, "get", return_value=FakeResponse(content=PNG_EDITED)
        ),
    ):
        text = run(
            "edit_image",
            {
                "image_path": str(world / "entries/lugares/torre-gris.md"),
                "instruction": "make it night",
            },
        )

    assert "Imagen editada correctamente" in text
    assert original.read_bytes() == PNG
    assert (original.parent / "torre-gris-v2.png").read_bytes() == PNG_EDITED
    content = post.call_args.kwargs["json"]["input"]["messages"][0]["content"]
    assert content[0]["image"].startswith("data:image/png;base64,")
    assert content[1] == {"text": "make it night"}


def test_edit_image_replace(monkeypatch, world):
    monkeypatch.setenv("DASHSCOPE_API_KEY", "sk-test")
    original = world / "images" / "lugares" / "torre-gris.png"
    original.parent.mkdir(parents=True)
    original.write_bytes(PNG)
    with (
        mock.patch.object(qwen_images.requests, "post", return_value=qwen_ok()) as post,
        mock.patch.object(
            qwen_images.requests, "get", return_value=FakeResponse(content=PNG_EDITED)
        ),
    ):
        run(
            "edit_image",
            {"image_path": str(original), "instruction": "x", "replace": True},
        )
    assert original.read_bytes() == PNG_EDITED
    assert post.call_args.args[0].startswith(QWEN_PAYG_BASE_URL)
