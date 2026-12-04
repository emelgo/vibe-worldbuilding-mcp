"""Path manipulation and validation utilities.

This module provides utilities for cleaning, validating, and manipulating
file paths used throughout the worldbuilding system.
"""

import os
import re
import unicodedata
from pathlib import Path
from typing import List, Optional

# Characters Windows does not allow in file names, plus anything that is not a
# letter, digit or hyphen once accents are stripped.
_WINDOWS_RESERVED_NAMES = {
    "con",
    "prn",
    "aux",
    "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}


def slugify(name: str) -> str:
    """Turn a display name into a portable slug for files, folders and URLs.

    The result is lowercase ASCII (accents and "ñ" are folded: "Señor
    Ávila" -> "senor-avila"), uses hyphens as separators and never contains
    characters that Windows, macOS or URLs treat specially.

    Args:
        name: Raw name to clean

    Returns:
        Slug suitable for file names and URLs
    """
    normalized = unicodedata.normalize("NFKD", name)
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")
    if not slug:
        slug = "sin-nombre"
    if slug in _WINDOWS_RESERVED_NAMES:
        slug = f"{slug}-1"
    return slug


def legacy_slug(name: str) -> str:
    """Slug produced by earlier versions (kept to find existing folders)."""
    return name.lower().replace(" ", "-").replace("_", "-")


def taxonomy_slug(world_path: Path, taxonomy: str) -> str:
    """Return the folder slug for a taxonomy, reusing a legacy folder if present.

    Worlds created by earlier versions may have folders such as
    ``organizations-&-guilds``. If such a folder already exists it is reused
    so existing worlds keep working; otherwise the portable slug is used.
    """
    new = slugify(taxonomy)
    old = legacy_slug(taxonomy)
    if old != new:
        if (world_path / "entries" / old).is_dir() or (
            world_path / "taxonomies" / f"{old}-overview.md"
        ).exists():
            return old
    return new


def display_name(name: str) -> str:
    """Capitalize only the first letter, as Spanish titles do.

    ``"la torre de los vientos"`` -> ``"La torre de los vientos"``; names that
    already carry capitals are kept as written.
    """
    name = name.strip()
    return name[:1].upper() + name[1:] if name else name


def entry_title(entry_file: Path) -> str:
    """Human title of an entry: its first ``# `` heading, else its file name.

    File names are ASCII slugs, so the heading is the only place where the
    real name (with accents and capitals) survives.
    """
    try:
        with open(entry_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("# "):
                    title = line[2:].strip()
                    if title:
                        return title
    except OSError:
        pass
    return display_name(entry_file.stem.replace("-", " "))


def get_worlds_base_dir() -> Path:
    """Folder where new worlds are created when no base directory is given.

    Uses the ``VIBE_WORLDBUILDING_DIR`` environment variable when set. This
    matters with Claude Desktop, whose working directory is not the user's
    project (on Windows it is usually the app's install folder).
    """
    configured = os.environ.get("VIBE_WORLDBUILDING_DIR", "").strip()
    if configured:
        return Path(configured).expanduser()
    return Path.cwd()


def resolve_user_path(raw_path: str) -> Path:
    """Resolve a path given by the client.

    Absolute paths and ``~`` are honoured. A relative path is looked up from
    the current directory first and then from ``VIBE_WORLDBUILDING_DIR``, so a
    world name like ``mi-mundo-20250101-120000`` works from Claude Desktop.
    """
    path = Path(raw_path.strip().strip('"')).expanduser()
    if path.is_absolute() or path.exists():
        return path
    candidate = get_worlds_base_dir() / path
    if candidate.exists():
        return candidate
    return path


def clean_name_for_filesystem(name: str) -> str:
    """Clean a name to be safe for use in file and directory names."""
    return slugify(name)


def extract_name_from_filename(file_path: Path) -> str:
    """Extract a display name from a filename.

    Args:
        file_path: Path to extract name from

    Returns:
        Display name with proper capitalization
    """
    # Get stem (filename without extension)
    stem = file_path.stem

    # Remove common suffixes
    stem = stem.replace("-overview", "")

    # Replace hyphens with spaces and capitalize the first letter
    return display_name(stem.replace("-", " "))


def find_world_root_directory(start_path: Path) -> Optional[Path]:
    """Find the world root directory by looking for identifying markers.

    Args:
        start_path: Path to start searching from

    Returns:
        Path to world root directory, or None if not found
    """
    current = start_path if start_path.is_dir() else start_path.parent

    while current != current.parent:
        # Look for world directory markers
        if (current / "README.md").exists() and (current / "overview").exists():
            return current
        current = current.parent

    return None


def extract_category_from_entry_path(file_path: Path) -> Optional[str]:
    """Extract taxonomy category from an entry file path.

    Args:
        file_path: Path to an entry file

    Returns:
        Category name, or None if not found
    """
    path_str = str(file_path)

    if "/entries/" in path_str:
        parts = path_str.split("/entries/")
        if len(parts) > 1:
            category_part = parts[1].split("/")[0]
            return category_part

    return None


def build_relative_path(base_path: Path, target_path: Path) -> str:
    """Build a relative path string from base to target.

    Args:
        base_path: Base directory path
        target_path: Target file/directory path

    Returns:
        Relative path as string
    """
    try:
        return str(target_path.relative_to(base_path))
    except ValueError:
        # If paths are not related, return absolute path
        return str(target_path)


def ensure_file_extension(file_path: Path, extension: str) -> Path:
    """Ensure a file path has the specified extension.

    Args:
        file_path: Original file path
        extension: Extension to ensure (with or without leading dot)

    Returns:
        Path with the correct extension
    """
    if not extension.startswith("."):
        extension = "." + extension

    if not str(file_path).endswith(extension):
        return file_path.with_suffix(extension)

    return file_path


def validate_world_directory(directory_path: Path) -> bool:
    """Validate that a directory is a proper world directory.

    Args:
        directory_path: Path to validate

    Returns:
        True if valid world directory, False otherwise
    """
    if not directory_path.exists() or not directory_path.is_dir():
        return False

    # Check for required subdirectories
    required_dirs = ["overview", "taxonomies", "entries"]
    for required_dir in required_dirs:
        if not (directory_path / required_dir).exists():
            return False

    return True


def get_taxonomy_name_from_overview_file(file_path: Path) -> Optional[str]:
    """Extract taxonomy name from an overview file path.

    Args:
        file_path: Path to taxonomy overview file

    Returns:
        Taxonomy name, or None if not a valid overview file
    """
    stem = file_path.stem
    if stem.endswith("-overview"):
        taxonomy_name = stem.replace("-overview", "")
        return extract_name_from_filename(Path(taxonomy_name))

    return None


def build_entry_file_path(
    world_path: Path, taxonomy: str, entry_name: str, extension: str = ".md"
) -> Path:
    """Build the full file path for an entry.

    Args:
        world_path: Path to the world directory
        taxonomy: Taxonomy name
        entry_name: Entry name
        extension: File extension

    Returns:
        Complete path to the entry file
    """
    clean_taxonomy = clean_name_for_filesystem(taxonomy)
    clean_entry = clean_name_for_filesystem(entry_name)

    return world_path / "entries" / clean_taxonomy / f"{clean_entry}{extension}"


def build_taxonomy_overview_path(
    world_path: Path, taxonomy: str, extension: str = ".md"
) -> Path:
    """Build the full file path for a taxonomy overview.

    Args:
        world_path: Path to the world directory
        taxonomy: Taxonomy name
        extension: File extension

    Returns:
        Complete path to the taxonomy overview file
    """
    clean_taxonomy = clean_name_for_filesystem(taxonomy)

    return world_path / "taxonomies" / f"{clean_taxonomy}-overview{extension}"


def list_taxonomy_directories(world_path: Path) -> List[str]:
    """List all taxonomy directories in a world.

    Args:
        world_path: Path to the world directory

    Returns:
        List of taxonomy names
    """
    entries_path = world_path / "entries"
    if not entries_path.exists():
        return []

    taxonomies = []
    for item in entries_path.iterdir():
        if item.is_dir():
            taxonomy_name = extract_name_from_filename(item)
            taxonomies.append(taxonomy_name)

    return sorted(taxonomies)
