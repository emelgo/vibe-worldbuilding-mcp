"""Configuration and constants for the Vibe Worldbuilding MCP."""

import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv

    # Look for .env in the project root
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    # dotenv not available, just use system environment
    pass

# Version information
VERSION = "1.0.0"
SERVER_NAME = "vibe-worldbuilding"

# Image generation with Qwen (Alibaba Cloud Model Studio).
# The key goes in DASHSCOPE_API_KEY (or QWEN_API_KEY). Token Plan keys start with
# "sk-sp-" and use the Token Plan host; other keys use the pay-as-you-go
# DashScope host. Both default to the Singapore region; QWEN_BASE_URL
# (".../api/v1") overrides the host and QWEN_IMAGE_MODEL the model.
QWEN_KEY_VARS = ("DASHSCOPE_API_KEY", "QWEN_API_KEY")
QWEN_DEFAULT_IMAGE_MODEL = "qwen-image-3.0-pro"
QWEN_TOKEN_PLAN_KEY_PREFIX = "sk-sp-"
QWEN_TOKEN_PLAN_BASE_URL = "https://token-plan.ap-southeast-1.maas.aliyuncs.com/api/v1"
QWEN_PAYG_BASE_URL = "https://dashscope-intl.aliyuncs.com/api/v1"
QWEN_GENERATION_PATH = "/services/aigc/multimodal-generation/generation"

# Seconds to wait for an image API response
IMAGE_REQUEST_TIMEOUT_SECONDS = 180

# Default values
DEFAULT_IMAGE_STYLE = "fantasy illustration"
DEFAULT_IMAGE_ASPECT_RATIO = "1:1"
DEFAULT_SITE_DIR = "site"
DEFAULT_UNIQUE_SUFFIX = "timestamp"

# File extensions and patterns
MARKDOWN_EXTENSION = ".md"
IMAGE_EXTENSION = ".png"

# Directory structure
WORLD_DIRECTORIES = ["overview", "taxonomies", "entries", "images", "notes", "metadata"]
CONTENT_SYMLINK_DIRS = ["overview", "taxonomies", "entries"]

# Taxonomy naming patterns
TAXONOMY_OVERVIEW_SUFFIX = "-overview"

# Markdown section headings written to and parsed from generated files
DESCRIPTION_SECTION = "Descripción"
OVERVIEW_SECTION = "Visión general"

# Build timeouts and limits
BUILD_TIMEOUT_SECONDS = 300  # 5 minutes
MAX_DESCRIPTION_LINES = 3  # Optimized for detailed image prompts
