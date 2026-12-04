"""Content processing module for the Vibe Worldbuilding MCP.

This module handles batch operations on entry content including description generation,
frontmatter management, and content analysis. It focuses on LLM-driven content
enhancement following the system's design principles.
"""

from pathlib import Path
from typing import Any, Dict, List

import mcp.types as types

from ..config import MARKDOWN_EXTENSION
from ..utils.content_parsing import (
    add_frontmatter_to_content,
    extract_description_from_content,
    extract_frontmatter,
)
from ..utils.path_helpers import display_name, entry_title, resolve_user_path, slugify


async def generate_entry_descriptions(
    arguments: dict[str, Any] | None,
) -> list[types.TextContent]:
    """Present entry content to client LLM for description generation.

    This tool presents entries without descriptions to the client LLM
    for intelligent description generation, following the LLM-first design principle.

    Args:
        arguments: Tool arguments containing world_directory

    Returns:
        List containing analysis prompt for the client LLM
    """
    if not arguments:
        return [
            types.TextContent(
                type="text", text="Error: no se han proporcionado argumentos"
            )
        ]

    world_directory = arguments.get("world_directory", "")

    if not world_directory:
        return [
            types.TextContent(type="text", text="Error: world_directory es obligatorio")
        ]

    try:
        world_path = resolve_user_path(world_directory)
        if not world_path.exists():
            return [
                types.TextContent(
                    type="text",
                    text=f"Error: la carpeta del mundo {world_directory} no existe",
                )
            ]

        entries_path = world_path / "entries"
        if not entries_path.exists():
            return [
                types.TextContent(
                    type="text", text="No se encuentra la carpeta de entradas"
                )
            ]

        entries_needing_descriptions = []

        # Find entries without descriptions
        for taxonomy_dir in entries_path.iterdir():
            if taxonomy_dir.is_dir():
                for entry_file in taxonomy_dir.glob(f"*{MARKDOWN_EXTENSION}"):
                    try:
                        with open(entry_file, "r", encoding="utf-8") as f:
                            content = f.read()

                        # Check if already has frontmatter with description
                        existing_frontmatter, main_content = extract_frontmatter(
                            content
                        )
                        if "description" not in existing_frontmatter:
                            entry_name = entry_title(entry_file)
                            taxonomy_name = display_name(
                                taxonomy_dir.name.replace("-", " ")
                            )

                            entries_needing_descriptions.append(
                                {
                                    "name": entry_name,
                                    "taxonomy": taxonomy_name,
                                    "content": main_content[:500]
                                    + ("..." if len(main_content) > 500 else ""),
                                    "file_path": str(
                                        entry_file.relative_to(world_path)
                                    ),
                                }
                            )
                    except Exception:
                        continue

        if not entries_needing_descriptions:
            return [
                types.TextContent(
                    type="text",
                    text="Todas las entradas ya tienen descripción en su frontmatter.",
                )
            ]

        # Create analysis prompt for LLM
        prompt = _create_description_generation_prompt(entries_needing_descriptions)
        return [types.TextContent(type="text", text=prompt)]

    except Exception as e:
        return [
            types.TextContent(
                type="text",
                text=f"Error al analizar las entradas para generar descripciones: {str(e)}",
            )
        ]


# add_frontmatter_to_entries function REMOVED
# This conflicted with LLM-first design principles.
# Use generate_entry_descriptions + add_entry_frontmatter workflow instead.


async def add_entry_frontmatter(
    arguments: dict[str, Any] | None,
) -> list[types.TextContent]:
    """Apply generated descriptions to entry frontmatter.

    Takes a list of entry names and descriptions from the client LLM
    and applies them as YAML frontmatter to the corresponding entry files.

    Args:
        arguments: Tool arguments containing world_directory and entry_descriptions list

    Returns:
        List containing summary of updated entries
    """
    if not arguments:
        return [
            types.TextContent(
                type="text", text="Error: no se han proporcionado argumentos"
            )
        ]

    world_directory = arguments.get("world_directory", "")
    entry_descriptions = arguments.get("entry_descriptions", [])

    if not world_directory or not entry_descriptions:
        return [
            types.TextContent(
                type="text",
                text="Error: world_directory y entry_descriptions son obligatorios",
            )
        ]

    try:
        world_path = resolve_user_path(world_directory)
        if not world_path.exists():
            return [
                types.TextContent(
                    type="text",
                    text=f"Error: la carpeta del mundo {world_directory} no existe",
                )
            ]

        entries_path = world_path / "entries"
        if not entries_path.exists():
            return [
                types.TextContent(
                    type="text", text="No se encuentra la carpeta de entradas"
                )
            ]

        updated_count = 0
        not_found_count = 0
        error_count = 0

        # Create a mapping of entry names to find files
        entry_file_map = {}
        for taxonomy_dir in entries_path.iterdir():
            if taxonomy_dir.is_dir():
                for entry_file in taxonomy_dir.glob(f"*{MARKDOWN_EXTENSION}"):
                    entry_file_map[entry_title(entry_file)] = entry_file
                    entry_file_map.setdefault(entry_file.stem, entry_file)

        # Apply descriptions
        for desc_entry in entry_descriptions:
            entry_name = desc_entry.get("name", "")
            description = desc_entry.get("description", "")

            if not entry_name or not description:
                error_count += 1
                continue

            entry_file = entry_file_map.get(entry_name) or entry_file_map.get(
                slugify(entry_name)
            )
            if entry_file is None:
                not_found_count += 1
                continue

            try:

                # Read existing content
                with open(entry_file, "r", encoding="utf-8") as f:
                    content = f.read()

                # Add frontmatter with description
                updated_content = add_frontmatter_to_content(
                    content, {"description": description}
                )

                # Write updated content
                with open(entry_file, "w", encoding="utf-8") as f:
                    f.write(updated_content)

                updated_count += 1

            except Exception as e:
                error_count += 1

        # Create summary
        summary = f"Descripciones aplicadas a las entradas:\n"
        summary += f"- Actualizadas: {updated_count} entradas\n"
        if not_found_count > 0:
            summary += f"- No encontradas: {not_found_count} entradas\n"
        if error_count > 0:
            summary += f"- Con errores: {error_count} entradas\n"

        return [types.TextContent(type="text", text=summary)]

    except Exception as e:
        return [
            types.TextContent(
                type="text",
                text=f"Error al añadir el frontmatter de las entradas: {str(e)}",
            )
        ]


def _create_description_generation_prompt(entries: List[Dict[str, str]]) -> str:
    """Create a prompt for the client LLM to generate entry descriptions."""
    prompt = """# Generación de descripciones de entradas

## Tarea
Genera descripciones concisas (100 palabras o menos) para las siguientes entradas de worldbuilding. Se usarán como frontmatter YAML para dar contexto al generar nuevas entradas.

## Pautas
- Escribe en español
- Máximo 100 palabras por descripción
- Céntrate en los aspectos más esenciales y distintivos
- Usa un estilo claro y atractivo que capte la esencia
- Evita repetir lo que ya es evidente por el título
- Haz que la descripción sea útil para alguien que necesite contexto rápido

## Entradas que necesitan descripción

"""

    for entry in entries:
        prompt += f"""### {entry['name']} ({entry['taxonomy']})
**Fichero**: {entry['file_path']}

**Extracto del contenido**:
{entry['content']}

**Descripción sugerida**: [Tu descripción de hasta 100 palabras]

---

"""

    prompt += """## Formato de respuesta
Para cada entrada, da una descripción con este formato:

**{Nombre de la entrada}**: [Tu descripción concisa]

## Instrucciones
Analiza los extractos anteriores y genera una descripción adecuada para cada entrada."""

    return prompt
