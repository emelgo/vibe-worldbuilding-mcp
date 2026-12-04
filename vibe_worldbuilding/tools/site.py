"""Static site generation tools for the Vibe Worldbuilding MCP.

This module builds static websites from worldbuilding content using Astro.
The Astro pages read the world straight from its folder, which is passed in the
``VIBE_WORLD_DIR`` environment variable (build) or written to the
``.vibe-world`` file in the project root (dev). No symbolic links are needed,
so it works the same on Windows, macOS and Linux.
"""

import os
import shutil
import stat
import subprocess
from pathlib import Path
from typing import Any

import mcp.types as types

from ..config import BUILD_TIMEOUT_SECONDS, CONTENT_SYMLINK_DIRS, DEFAULT_SITE_DIR
from ..utils.path_helpers import resolve_user_path

WORLD_POINTER_FILE = ".vibe-world"


async def build_static_site(
    arguments: dict[str, Any] | None,
) -> list[types.TextContent]:
    """Build a static website for a specific world using Astro.

    Supports three actions:
    - 'build': Generate static files in the world's site directory
    - 'dev': Set up development environment with symlinks
    - 'preview': Provide instructions for serving built site

    Args:
        arguments: Tool arguments containing world_directory, action, and site_dir

    Returns:
        List containing success/error message and instructions
    """
    if not arguments:
        return [
            types.TextContent(type="text", text="Error: world_directory es obligatorio")
        ]

    world_directory = arguments.get("world_directory", "")
    action = arguments.get("action", "build")
    site_dir = arguments.get("site_dir", DEFAULT_SITE_DIR)

    if not world_directory:
        return [
            types.TextContent(type="text", text="Error: world_directory es obligatorio")
        ]

    try:
        # Validate environment and world directory
        world_path, script_dir = _validate_build_environment(world_directory)

        if action == "build":
            return await _handle_build_action(world_path, script_dir, site_dir)
        elif action == "dev":
            return _handle_dev_action(world_path, script_dir)
        elif action == "preview":
            return _handle_preview_action(world_path, site_dir)
        else:
            return [
                types.TextContent(
                    type="text",
                    text=f"Acción desconocida: {action}. Usa 'build', 'dev' o 'preview'.",
                )
            ]

    except subprocess.TimeoutExpired:
        return [
            types.TextContent(
                type="text",
                text="La construcción superó el límite de 5 minutos. El proyecto puede ser demasiado grande o haber un problema en el proceso de construcción.",
            )
        ]
    except FileNotFoundError:
        return [
            types.TextContent(
                type="text",
                text="Error: no se encuentra npm. Asegúrate de tener Node.js y npm instalados.",
            )
        ]
    except Exception as e:
        return [
            types.TextContent(
                type="text", text=f"Error al construir la web estática: {str(e)}"
            )
        ]


def _validate_build_environment(world_directory: str) -> tuple[Path, Path]:
    """Validate the build environment and world directory.

    Args:
        world_directory: Path to the world directory

    Returns:
        Tuple of (absolute world_path, script_dir)

    Raises:
        Exception: If validation fails
    """
    world_path = resolve_user_path(world_directory)
    if not world_path.exists():
        raise Exception(f"Error: la carpeta del mundo {world_directory} no existe")
    world_path = world_path.resolve()

    # Check if it's a valid world directory (has overview folder)
    if not (world_path / "overview").exists():
        raise Exception(
            f"Error: {world_directory} no es una carpeta de mundo válida (no tiene carpeta overview)"
        )

    # The project root is where astro.config.mjs lives
    script_dir = Path(__file__).parent.parent.parent.absolute()

    if not (script_dir / "astro.config.mjs").exists():
        raise Exception(
            f"Error: no se encuentra astro.config.mjs en {script_dir}. Asegúrate de que Astro está configurado en la carpeta del proyecto."
        )

    if not (script_dir / "node_modules").exists():
        raise Exception(
            f"Error: no se encuentra node_modules en {script_dir}. Abre un terminal en esa carpeta y ejecuta 'npm install'."
        )

    return world_path, script_dir


def _find_npm() -> str:
    """Locate npm. On Windows it is ``npm.cmd``, which subprocess cannot find by
    the bare name ``npm``, so resolve the full path first."""
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if not npm:
        raise FileNotFoundError("npm")
    return npm


def _is_link_or_junction(path: Path) -> bool:
    """True for symbolic links and Windows directory junctions."""
    if path.is_symlink():
        return True
    isjunction = getattr(os.path, "isjunction", None)  # Python 3.12+
    if isjunction and isjunction(path):
        return True
    try:
        attrs = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return bool(attrs & reparse)


def _remove_legacy_content_links(script_dir: Path) -> None:
    """Remove the links that older versions created in ``src/content``.

    Only links, junctions and plain files are removed (a Windows checkout turns
    the old links into small text files). Real directories are never deleted,
    so a junction is never followed into the world's own files.
    """
    content_dir = script_dir / "src" / "content"
    for name in CONTENT_SYMLINK_DIRS:
        path = content_dir / name
        if not (path.exists() or path.is_symlink()):
            continue
        try:
            if _is_link_or_junction(path):
                try:
                    path.unlink()
                except (IsADirectoryError, PermissionError, OSError):
                    os.rmdir(path)  # junctions and Windows directory links
            elif path.is_file():
                path.unlink()
        except OSError:
            pass


def _write_world_pointer(script_dir: Path, world_path: Path) -> None:
    """Remember the active world for ``npm run dev``."""
    (script_dir / WORLD_POINTER_FILE).write_text(str(world_path), encoding="utf-8")


async def _handle_build_action(
    world_path: Path, script_dir: Path, site_dir: str
) -> list[types.TextContent]:
    """Handle the build action for static site generation.

    Args:
        world_path: Absolute path to the world directory
        script_dir: Path to the project root directory
        site_dir: Name of the site directory

    Returns:
        List containing build result message
    """
    world_name = world_path.name
    npm = _find_npm()
    _remove_legacy_content_links(script_dir)
    _write_world_pointer(script_dir, world_path)

    # Remove stale output from an earlier build
    stale_dist = script_dir / "dist"
    if stale_dist.exists():
        shutil.rmtree(stale_dist, ignore_errors=True)

    env = dict(os.environ)
    env["VIBE_WORLD_DIR"] = str(world_path)

    result = subprocess.run(
        [npm, "run", "build"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=BUILD_TIMEOUT_SECONDS,
        cwd=script_dir,
        env=env,
    )

    if result.returncode == 0:
        return _handle_successful_build(script_dir, world_path, world_name, site_dir)

    return [
        types.TextContent(
            type="text",
            text=f"La construcción falló con el código de salida {result.returncode}\n\nErrores:\n{result.stderr}\n\nSalida:\n{result.stdout}",
        )
    ]


def _handle_dev_action(world_path: Path, script_dir: Path) -> list[types.TextContent]:
    """Prepare ``npm run dev`` for a world.

    Args:
        world_path: Absolute path to the world directory
        script_dir: Path to the project root directory

    Returns:
        List containing development setup instructions
    """
    _remove_legacy_content_links(script_dir)
    _write_world_pointer(script_dir, world_path)

    return [
        types.TextContent(
            type="text",
            text=f"✅ ¡Entorno de desarrollo listo para {world_path.name}!\n\nPara arrancar el servidor de desarrollo:\n1. Abre un terminal en {script_dir}\n2. Ejecuta: npm run dev\n3. Abre http://localhost:4321\n\nEl mundo activo se guarda en el fichero {WORLD_POINTER_FILE}; vuelve a usar esta acción para cambiar de mundo.",
        )
    ]


def _handle_preview_action(world_path: Path, site_dir: str) -> list[types.TextContent]:
    """Handle the preview action for serving built sites.

    Args:
        world_path: Path to the world directory
        site_dir: Name of the site directory

    Returns:
        List containing preview instructions
    """
    site_path = world_path / site_dir
    if not site_path.exists():
        return [
            types.TextContent(
                type="text",
                text=f"No hay ninguna web construida en {site_path}. Ejecuta antes la acción build.",
            )
        ]

    return [
        types.TextContent(
            type="text",
            text=f"Para previsualizar la web construida de {world_path.name}:\n\n1. Abre un terminal en: {site_path}\n2. Ejecuta: python -m http.server 8000 (en Windows también vale: py -m http.server 8000)\n3. Abre: http://localhost:8000\n\nAbrir index.html con doble clic no funciona bien porque los enlaces son absolutos; usa un servidor.",
        )
    ]


def _handle_successful_build(
    script_dir: Path, world_path: Path, world_name: str, site_dir: str
) -> list[types.TextContent]:
    """Handle a successful build by moving files and counting assets.

    Args:
        script_dir: Path to the project root directory
        world_path: Path to the world directory
        world_name: Name of the world
        site_dir: Name of the site directory

    Returns:
        List containing success message with build details
    """
    # Move the built site from dist to the world's site directory
    source_dist = script_dir / "dist"
    target_site = world_path / site_dir

    # Remove existing site directory if it exists
    if target_site.exists():
        shutil.rmtree(target_site)

    # Move the built site
    if source_dist.exists():
        shutil.move(str(source_dist), str(target_site))

        # Copy the world's images directory to the site
        world_images_path = world_path / "images"
        if world_images_path.exists():
            site_images_path = target_site / "images"
            # Important: Remove the entire images directory first to avoid accumulation
            if site_images_path.exists():
                shutil.rmtree(site_images_path)
            # Copy only this world's images
            shutil.copytree(world_images_path, site_images_path)

        # Count generated files
        html_files = list(target_site.rglob("*.html"))
        asset_files = list(target_site.rglob("*.css")) + list(target_site.rglob("*.js"))

        return [
            types.TextContent(
                type="text",
                text=f"✅ ¡Web estática de {world_name} construida correctamente!\n\nUbicación: {target_site.absolute()}\nSe han generado {len(html_files)} páginas HTML y {len(asset_files)} ficheros de recursos.\n\nPara servir la web en local:\n- Ve a {target_site}\n- Ejecuta 'python -m http.server 8000' o cualquier servidor de ficheros estáticos\n- Abre http://localhost:8000",
            )
        ]
    else:
        return [
            types.TextContent(
                type="text",
                text="La construcción terminó, pero no se encuentra la carpeta dist. Puede haber un problema en la configuración de la construcción.",
            )
        ]


# Tool router for site operations
SITE_HANDLERS = {
    "build_static_site": build_static_site,
}


async def handle_site_tool(
    name: str, arguments: dict[str, Any] | None
) -> list[types.TextContent]:
    """Route site tool calls to appropriate handlers.

    Args:
        name: Tool name
        arguments: Tool arguments

    Returns:
        Tool execution result

    Raises:
        ValueError: If tool name is not recognized
    """
    if name not in SITE_HANDLERS:
        raise ValueError(f"Unknown site tool: {name}")

    return await SITE_HANDLERS[name](arguments)
