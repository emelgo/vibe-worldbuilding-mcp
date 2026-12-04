"""Taxonomy management tools for the Vibe Worldbuilding MCP.

This module handles the creation and management of taxonomies, which are
classification systems for organizing world elements into categories.
"""

from pathlib import Path
from typing import Any

import mcp.types as types

from ..config import (
    DESCRIPTION_SECTION,
    FAL_API_KEY,
    FAL_API_URL,
    FAL_AVAILABLE,
    IMAGE_EXTENSION,
    MARKDOWN_EXTENSION,
    TAXONOMY_OVERVIEW_SUFFIX,
)
from ..utils.path_helpers import display_name, resolve_user_path, taxonomy_slug

if FAL_AVAILABLE:
    import requests


async def create_taxonomy_with_llm_guidelines(arguments: dict[str, Any] | None) -> list[types.TextContent]:
    """Create a taxonomy with LLM-generated guidelines in a single streamlined workflow.
    
    This tool presents the guidelines generation prompt to the LLM and waits for 
    the guidelines response in the same conversation flow, then creates the taxonomy.
    
    Args:
        arguments: Tool arguments containing world_directory, taxonomy_name, taxonomy_description, and llm_generated_guidelines
        
    Returns:
        List containing either guidelines prompt OR creation confirmation
    """
    if not arguments:
        return [types.TextContent(type="text", text="Error: no se han proporcionado argumentos")]

    world_directory = arguments.get("world_directory", "")
    taxonomy_name = arguments.get("taxonomy_name", "")
    taxonomy_description = arguments.get("taxonomy_description", "")
    llm_generated_guidelines = arguments.get("llm_generated_guidelines", "")

    if not all([world_directory, taxonomy_name, taxonomy_description]):
        return [
            types.TextContent(
                type="text",
                text="Error: world_directory, taxonomy_name y taxonomy_description son obligatorios",
            )
        ]

    # If no LLM guidelines provided, return prompt for LLM to generate them
    if not llm_generated_guidelines.strip():
        guidelines_prompt = _create_guidelines_prompt(taxonomy_name, taxonomy_description)
        
        return [types.TextContent(type="text", text=f"""{guidelines_prompt}

**Siguiente paso:** cuando hayas generado las directrices, vuelve a llamar a esta herramienta con los mismos parámetros y tus directrices en el parámetro `llm_generated_guidelines` para crear la taxonomía.""")]

    # Otherwise, create the taxonomy with the LLM-generated guidelines
    return await _create_taxonomy_structure(
        world_directory, taxonomy_name, taxonomy_description, llm_generated_guidelines
    )


async def create_taxonomy(arguments: dict[str, Any] | None) -> list[types.TextContent]:
    """Create a taxonomy with LLM-generated guidelines.

    This function either:
    1. When called without custom_guidelines: Creates a prompt for the LLM to generate guidelines
    2. When called with custom_guidelines: Creates the actual taxonomy structure with those guidelines

    Args:
        arguments: Tool arguments containing world_directory, taxonomy_name, taxonomy_description, and optional custom_guidelines

    Returns:
        List containing either guidelines prompt or creation confirmation
    """
    if not arguments:
        return [types.TextContent(type="text", text="Error: no se han proporcionado argumentos")]

    world_directory = arguments.get("world_directory", "")
    taxonomy_name = arguments.get("taxonomy_name", "")
    taxonomy_description = arguments.get("taxonomy_description", "")
    custom_guidelines = arguments.get("custom_guidelines", "")

    if not all([world_directory, taxonomy_name, taxonomy_description]):
        return [
            types.TextContent(
                type="text",
                text="Error: world_directory, taxonomy_name y taxonomy_description son obligatorios",
            )
        ]

    # If no guidelines provided, return prompt for LLM to generate them
    if not custom_guidelines.strip():
        guidelines_prompt = _create_guidelines_prompt(
            taxonomy_name, taxonomy_description
        )
        return [types.TextContent(type="text", text=guidelines_prompt)]

    # Otherwise, create the taxonomy with the provided guidelines
    return await _create_taxonomy_structure(
        world_directory, taxonomy_name, taxonomy_description, custom_guidelines
    )


async def _create_taxonomy_structure(
    world_directory: str,
    taxonomy_name: str,
    taxonomy_description: str,
    custom_guidelines: str,
) -> list[types.TextContent]:
    """Create the actual taxonomy structure with guidelines.

    Args:
        world_directory: Path to the world directory
        taxonomy_name: Name of the taxonomy
        taxonomy_description: Description of the taxonomy
        custom_guidelines: LLM-generated guidelines for the taxonomy

    Returns:
        List containing success message with created taxonomy details
    """
    try:
        world_path = resolve_user_path(world_directory)
        if not world_path.exists():
            return [
                types.TextContent(
                    type="text",
                    text=f"Error: la carpeta del mundo {world_directory} no existe",
                )
            ]

        # Clean taxonomy name for file system use
        clean_taxonomy_name = taxonomy_slug(world_path, taxonomy_name)

        # Create taxonomies directory
        taxonomies_dir = world_path / "taxonomies"
        taxonomies_dir.mkdir(exist_ok=True)

        # Create entries directory for this taxonomy
        entries_dir = world_path / "entries" / clean_taxonomy_name
        entries_dir.mkdir(parents=True, exist_ok=True)

        # Create taxonomy overview file
        taxonomy_overview_path = (
            taxonomies_dir
            / f"{clean_taxonomy_name}{TAXONOMY_OVERVIEW_SUFFIX}{MARKDOWN_EXTENSION}"
        )

        # Build the complete taxonomy overview content
        overview_content = f"""# {display_name(taxonomy_name)}: visión general de la taxonomía

## {DESCRIPTION_SECTION}
{taxonomy_description}

{custom_guidelines}

## Filosofía de escritura
Estas directrices son marcos flexibles, no plantillas rígidas. Cada entrada debe contar su propia historia manteniendo la coherencia con el tono y la sensación del mundo. Prioriza una escritura atractiva e inmersiva que dé vida a cada elemento con detalles vívidos, perspectivas interesantes y conexiones naturales con otros elementos del mundo.
"""

        with open(taxonomy_overview_path, "w", encoding="utf-8") as f:
            f.write(overview_content)

        # Create response
        relative_overview_path = str(taxonomy_overview_path.relative_to(world_path))
        relative_entries_path = str(entries_dir.relative_to(world_path))

        return [
            types.TextContent(
                type="text",
                text=f"¡Taxonomía '{taxonomy_name}' creada correctamente!\n\nFicheros creados:\n- Visión general: {relative_overview_path}\n- Carpeta de entradas: {relative_entries_path}\n\nLa taxonomía ya está lista para crear entradas. Usa la herramienta create_world_entry para añadir entradas de {taxonomy_name.lower()}.",
            )
        ]

    except Exception as e:
        return [
            types.TextContent(type="text", text=f"Error al crear la taxonomía: {str(e)}")
        ]


def _create_guidelines_prompt(taxonomy_name: str, taxonomy_description: str) -> str:
    """Create a comprehensive prompt for LLM to generate flexible taxonomy guidelines."""
    return f"""# Generación de directrices de taxonomía

## Tarea
Genera directrices flexibles de estructura de entradas para una taxonomía llamada "{taxonomy_name}" con esta descripción: {taxonomy_description}

**Escribe todo en español.**

## Filosofía central
Estas directrices deben ser **marcos flexibles**, no plantillas rígidas. Quien escriba debe sentirse libre de adaptar la estructura a lo que mejor sirva a la historia de cada entrada.

## Formato de salida obligatorio

Genera las directrices completas con esta estructura exacta:

```markdown
## Directrices de entrada para {display_name(taxonomy_name)}
Estas directrices ofrecen un marco flexible: adapta las secciones a la historia de cada entrada.

### Elementos principales (incluye la mayoría)
- **[Nombre de la sección]**: [qué suele cubrir, con notas de flexibilidad]
- **[Nombre de la sección]**: [qué suele cubrir, con notas de flexibilidad]
- **[Nombre de la sección]**: [qué suele cubrir, con notas de flexibilidad]

### Elementos adicionales (úsalos cuando aporten)
- **[Nombre de la sección]**: [cuándo aporta valor a la entrada]
- **[Nombre de la sección]**: [cuándo aporta valor a la entrada]
- **[Nombre de la sección]**: [cuándo aporta valor a la entrada]

## Pautas de escritura
- **Extensión**: unas 300-400 palabras para las entradas iniciales (amplía si la historia lo pide)
- **Voz**: mejor una escritura atractiva e inmersiva que una descripción sosa
- **Estilo**: mezcla precisión documental con garra narrativa; incluye citas, documentos del mundo y perspectivas interesantes
- **Conexiones**: integra de forma natural referencias a entradas existentes
- **Personalidad**: cada entrada debe ser distintiva y memorable

## Enfoque del contenido
- Usa citas, documentos u observaciones del propio mundo cuando enriquezcan la entrada
- Incluye detalles concretos y vívidos que den vida al elemento
- Muestra relaciones y conflictos en lugar de solo enumerarlos
- Escribe desde ángulos interesantes: las notas de un erudito, el relato de un viajero, informes contradictorios
- Haz que cada entrada parezca tener personalidad e historia propias
```

## Pautas para tu respuesta
- Destaca la **flexibilidad**: son guías, no reglas rígidas
- Céntrate en lo que hace atractivas las entradas de este tipo de taxonomía
- Considera enfoques narrativos propios de este tipo de elemento
- Propón 3-4 elementos principales y 3-4 adicionales
- Fomenta una escritura creativa e inmersiva
- Piensa en qué haría memorables y distintivas las entradas de esta taxonomía

Genera ahora las directrices completas:"""


# Tool router for taxonomy operations
TAXONOMY_HANDLERS = {
    "create_taxonomy": create_taxonomy,
    "create_taxonomy_with_llm_guidelines": create_taxonomy_with_llm_guidelines,
}


async def handle_taxonomy_tool(
    name: str, arguments: dict[str, Any] | None
) -> list[types.TextContent]:
    """Route taxonomy tool calls to appropriate handlers.

    Args:
        name: Tool name
        arguments: Tool arguments

    Returns:
        Tool execution result

    Raises:
        ValueError: If tool name is not recognized
    """
    if name not in TAXONOMY_HANDLERS:
        raise ValueError(f"Unknown taxonomy tool: {name}")

    return await TAXONOMY_HANDLERS[name](arguments)
