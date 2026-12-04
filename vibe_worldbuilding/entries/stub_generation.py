"""Stub generation module for the Vibe Worldbuilding MCP.

This module handles automatic stub entry creation through LLM analysis.
It identifies entities mentioned in content that deserve their own entries
and creates minimal stub entries for future development.
"""

from pathlib import Path
from typing import Any, Dict, List

import mcp.types as types

from ..config import MARKDOWN_EXTENSION
from ..utils.content_parsing import add_frontmatter_to_content
from ..utils.path_helpers import display_name, resolve_user_path, taxonomy_slug
from .utilities import (
    clean_name,
    create_basic_taxonomy,
    get_existing_entries_with_descriptions,
    get_existing_taxonomies,
    taxonomy_exists,
)

# identify_stub_candidates function REMOVED
# This functionality is already built into create_world_entry.
# Stub analysis is automatically provided when creating entries.


async def create_stub_entries(
    arguments: dict[str, Any] | None,
) -> list[types.TextContent]:
    """Create multiple stub entries based on LLM analysis.

    Processes a list of stub entries, creating files and optionally
    new taxonomies as needed. Skips existing entries and provides
    comprehensive reporting.

    Args:
        arguments: Tool arguments containing world_directory and stub_entries list

    Returns:
        List containing summary of created stubs and taxonomies
    """
    if not arguments:
        return [
            types.TextContent(
                type="text", text="Error: no se han proporcionado argumentos"
            )
        ]

    world_directory = arguments.get("world_directory", "")
    stub_entries = arguments.get("stub_entries", [])

    if not world_directory or not stub_entries:
        return [
            types.TextContent(
                type="text",
                text="Error: world_directory y stub_entries son obligatorios",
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

        created_stubs = []
        created_taxonomies = []

        for stub in stub_entries:
            stub_result = _process_single_stub(world_path, stub)
            if stub_result["created_stub"]:
                created_stubs.append(stub_result["stub_info"])
            if stub_result["created_taxonomy"]:
                created_taxonomies.append(stub_result["taxonomy_name"])

        # Generate summary response
        return _create_stub_summary_response(created_stubs, created_taxonomies)

    except Exception as e:
        return [
            types.TextContent(
                type="text", text=f"Error al crear las entradas esbozo: {str(e)}"
            )
        ]


def generate_stub_analysis(
    world_path: Path, entry_name: str, taxonomy: str, entry_content: str
) -> str:
    """Generate the auto-stub analysis section for entry creation response."""
    try:
        existing_taxonomies = get_existing_taxonomies(world_path)
        existing_entries = get_existing_entries_with_descriptions(world_path)

        # Create a concise analysis prompt
        analysis_info = f"""

## 🔗 Análisis de esbozos disponible

El sistema ha analizado «{entry_name}» y puede identificar entidades que quizá merezcan su propia entrada.

**Disponible como referencia:**
- Taxonomías: {', '.join(existing_taxonomies) if existing_taxonomies else 'ninguna'}
- Entradas existentes: {len(existing_entries)} entradas en {len(set(entry['taxonomy'] for entry in existing_entries))} taxonomías

**Para generar esbozos:** revisa el contenido de esta entrada, identifica las entidades que merezcan su propia entrada y usa `create_stub_entries` para crearlas."""

        return analysis_info

    except Exception:
        return ""


def _create_analysis_prompt(
    entry_name: str,
    taxonomy: str,
    entry_content: str,
    existing_taxonomies: List[str],
    existing_entries: List[Dict[str, str]],
) -> str:
    """Create the stub candidate analysis prompt."""
    taxonomies_list = (
        "\n".join([f"- {tax}" for tax in existing_taxonomies])
        if existing_taxonomies
        else "- No hay taxonomías"
    )

    # Include descriptions for better context
    if existing_entries:
        entries_list = "\n".join(
            [
                f"- **{entry['name']}** ({entry['taxonomy']}): {entry.get('description', 'Sin descripción')[:100]}{'...' if len(entry.get('description', '')) > 100 else ''}"
                for entry in existing_entries
            ]
        )
    else:
        entries_list = "- No hay entradas"

    return f"""# Análisis de candidatos a esbozo

## Tarea
Analiza la siguiente entrada de worldbuilding e identifica las entidades que deberían convertirse en nuevas entradas esbozo de este mundo.

## Entrada analizada
**Nombre**: {entry_name}
**Taxonomía**: {taxonomy}

**Contenido**:
{entry_content}

## Taxonomías disponibles
{taxonomies_list}

## Entradas existentes (no crees esbozos para estas)
{entries_list}

## Qué tienes que hacer
Identifica las entidades mencionadas en esta entrada que deberían convertirse en nuevas entradas esbozo. Para cada candidata, indica:

1. **Nombre de la entidad**: el nombre de la entidad
2. **Taxonomía sugerida**: a qué taxonomía debería pertenecer (elige una de las existentes o propón una nueva)
3. **Descripción breve**: 1 o 2 frases que expliquen qué es la entidad
4. **Por qué necesita un esbozo**: una breve explicación de por qué merece su propia entrada

## Pautas
- Sugiere solo entidades con suficiente peso para tener su propia página
- No crees esbozos para detalles menores o menciones de pasada
- Piensa si de cada entidad se podría desarrollar contenido con sentido
- No sugieras entidades que ya existan en el mundo
- Céntrate en nombres propios, lugares importantes, personas relevantes, objetos únicos, etc.
- Prefiere las taxonomías existentes, pero propón nuevas si hace falta
- Escribe las descripciones en español

## Formato de respuesta
Para cada candidata, usa este formato:

**Nombre de la entidad**: [Nombre]
**Taxonomía**: [Taxonomía sugerida]
**Descripción**: [Descripción de 1 o 2 frases]
**Justificación**: [Por qué necesita un esbozo]

Si no encuentras candidatas, responde simplemente «No se han identificado candidatos a esbozo».

## Análisis
Analiza el contenido anterior e identifica los candidatos a esbozo:"""


def _process_single_stub(world_path: Path, stub: Dict[str, Any]) -> Dict[str, Any]:
    """Process a single stub entry creation."""
    name = stub.get("name", "")
    taxonomy = stub.get("taxonomy", "")
    description = stub.get("description", "")
    create_taxonomy = stub.get("create_taxonomy", False)

    result = {
        "created_stub": False,
        "created_taxonomy": False,
        "stub_info": None,
        "taxonomy_name": None,
    }

    if not all([name, taxonomy, description]):
        return result

    clean_taxonomy = taxonomy_slug(world_path, taxonomy)
    clean_entry_name = clean_name(name)

    # Create taxonomy if needed
    if create_taxonomy and not taxonomy_exists(world_path, clean_taxonomy):
        create_basic_taxonomy(world_path, taxonomy, clean_taxonomy)
        result["created_taxonomy"] = True
        result["taxonomy_name"] = taxonomy

    # Skip if taxonomy doesn't exist and we're not creating it
    if not taxonomy_exists(world_path, clean_taxonomy):
        return result

    # Create stub entry
    entry_path = world_path / "entries" / clean_taxonomy
    entry_path.mkdir(parents=True, exist_ok=True)

    entry_file = entry_path / f"{clean_entry_name}{MARKDOWN_EXTENSION}"

    # Skip if entry already exists
    if entry_file.exists():
        return result

    # Create stub content with frontmatter
    stub_content = f"""# {name}

{description}

---
*Esta es una entrada esbozo. Merece un desarrollo más detallado.*

---
*Entrada de la taxonomía {display_name(taxonomy)}*
"""

    # Add frontmatter with description and article type
    final_stub_content = add_frontmatter_to_content(
        stub_content, {"description": description, "article_type": "stub"}
    )

    with open(entry_file, "w", encoding="utf-8") as f:
        f.write(final_stub_content)

    result["created_stub"] = True
    result["stub_info"] = {
        "name": name,
        "taxonomy": taxonomy,
        "file": f"entries/{clean_taxonomy}/{clean_entry_name}{MARKDOWN_EXTENSION}",
    }

    return result


def _create_stub_summary_response(
    created_stubs: List[Dict[str, str]], created_taxonomies: List[str]
) -> list[types.TextContent]:
    """Create summary response for stub creation."""
    if not created_stubs and not created_taxonomies:
        return [
            types.TextContent(
                type="text",
                text="No se ha creado ninguna entrada esbozo ni taxonomía nueva. Puede que todas las entidades sugeridas ya existan.",
            )
        ]

    response_parts = []

    if created_taxonomies:
        taxonomies_list = ", ".join(created_taxonomies)
        response_parts.append(f"**Taxonomías nuevas creadas:** {taxonomies_list}")

    if created_stubs:
        response_parts.append(f"**Entradas esbozo creadas:** {len(created_stubs)}")
        for stub in created_stubs:
            response_parts.append(
                f"- **{stub['name']}** ({stub['taxonomy']}): {stub['file']}"
            )

    response_text = "# Resumen de esbozos creados\n\n" + "\n\n".join(response_parts)
    response_text += "\n\n*Estas entradas esbozo son la base para desarrollar contenido más adelante. Cada una puede ampliarse con más detalle a medida que crezca el mundo.*"

    return [types.TextContent(type="text", text=response_text)]
