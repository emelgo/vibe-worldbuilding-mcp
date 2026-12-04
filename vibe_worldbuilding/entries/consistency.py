"""Consistency analysis and improvement module for the Vibe Worldbuilding MCP.

This module provides tools for analyzing multiple world entries to identify
consistency issues and apply improvements. It follows the LLM-first design
principle by outsourcing the actual consistency analysis to the client LLM.
"""

import random
from pathlib import Path
from typing import Any, Dict, List

import mcp.types as types

from ..config import MARKDOWN_EXTENSION
from ..utils.path_helpers import entry_title, resolve_user_path


async def analyze_world_consistency(
    arguments: dict[str, Any] | None,
) -> list[types.TextContent]:
    """Analyze multiple entries for consistency issues.

    This tool loads multiple world entries and presents them to the client LLM
    for consistency analysis. The LLM identifies inconsistencies, missing
    connections, and opportunities for improvement.

    Args:
        arguments: Tool arguments containing:
            - world_directory: Path to the world directory
            - entry_count: Number of entries to analyze (default: 15)

    Returns:
        List containing analysis prompt for the client LLM with entry content
        and instructions for consistency analysis
    """
    if not arguments:
        return [
            types.TextContent(
                type="text", text="Error: no se han proporcionado argumentos"
            )
        ]

    world_directory = arguments.get("world_directory", "")
    entry_count = arguments.get("entry_count", 15)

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

        # Collect all available entries
        all_entries = []
        for taxonomy_dir in entries_path.iterdir():
            if taxonomy_dir.is_dir():
                for entry_file in taxonomy_dir.glob(f"*{MARKDOWN_EXTENSION}"):
                    all_entries.append(
                        {
                            "taxonomy": taxonomy_dir.name,
                            "file": entry_file,
                            "name": entry_title(entry_file),
                        }
                    )

        if not all_entries:
            return [types.TextContent(type="text", text="No hay entradas que analizar")]

        # Select random entries for analysis
        selected_entries = random.sample(
            all_entries, min(entry_count, len(all_entries))
        )

        # Load entry content
        entries_content = []
        for entry in selected_entries:
            try:
                with open(entry["file"], "r", encoding="utf-8") as f:
                    content = f.read()
                entries_content.append(
                    {
                        "taxonomy": entry["taxonomy"],
                        "name": entry["name"],
                        "path": str(entry["file"]),
                        "content": content,
                    }
                )
            except Exception as e:
                continue

        if not entries_content:
            return [
                types.TextContent(
                    type="text",
                    text="Error: no se ha podido cargar el contenido de ninguna entrada",
                )
            ]

        # Create analysis prompt
        prompt = _create_consistency_analysis_prompt(entries_content)

        return [types.TextContent(type="text", text=prompt)]

    except Exception as e:
        return [
            types.TextContent(
                type="text", text=f"Error al analizar la coherencia del mundo: {str(e)}"
            )
        ]


def _create_consistency_analysis_prompt(entries: List[Dict]) -> str:
    """Create a comprehensive prompt for LLM consistency analysis."""
    prompt = f"""# Análisis de coherencia del mundo

## Tarea
Analiza las siguientes {len(entries)} entradas del mundo en busca de problemas de coherencia y de oportunidades para mejorar las conexiones entre ellas.

## Entradas que analizar

"""

    for entry in entries:
        prompt += f"""### {entry['name']} ({entry['taxonomy']})
**Fichero**: {entry['path']}

{entry['content']}

---

"""

    prompt += """## Instrucciones de análisis

Analiza estas entradas e identifica:

1. **Incoherencias**
   - Nombres escritos de forma distinta en distintas entradas
   - Hechos o descripciones contradictorios
   - Conflictos de cronología

2. **Conexiones que faltan**
   - Personajes, lugares o cosas mencionados pero no enlazados
   - Relaciones evidentes que no se explicitan
   - Acontecimientos que deberían conectar varias entradas

3. **Oportunidades de mejora**
   - Sitios donde añadir referencias cruzadas
   - Detalles que reforzarían el mundo
   - Mejoras de coherencia

## Formato de salida

Para cada problema u oportunidad, indica:
- **Fichero que editar**: ruta completa del fichero
- **Texto actual**: el texto exacto que hay que cambiar
- **Texto nuevo**: por qué sustituirlo
- **Motivo**: breve explicación de por qué mejora la coherencia

Escribe los cambios en español y aplícalos con las herramientas Edit o MultiEdit."""

    return prompt
