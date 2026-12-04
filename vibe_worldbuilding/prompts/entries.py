"""Entry-related prompts for creating and working with world entries.

This module contains prompts for creating detailed entries and working
with specific world elements within taxonomies.
"""

import mcp.types as types


def get_world_entry_prompt() -> types.GetPromptResult:
    """Get the prompt for creating detailed world entries."""
    return types.GetPromptResult(
        description="Crear entradas detalladas del mundo",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Crear entradas detalladas del mundo

Vamos a profundizar en un elemento concreto de tu mundo y a crear una entrada completa que le dé vida.

## Tipos de entradas

**Lugares**
- Ciudades, regiones, hitos o edificios
- Incluye geografía, cultura, historia y rasgos destacados

**Personajes y seres**
- Individuos, especies o grupos importantes
- Cubre aspecto, personalidad, capacidades y relaciones

**Objetos y artefactos**
- Objetos mágicos, tecnologías u objetos significativos
- Detalla función, historia, aspecto e impacto

**Acontecimientos y fenómenos**
- Hechos históricos, fenómenos naturales o situaciones en curso
- Explica causas, efectos, cronología e importancia

**Sistemas y conceptos**
- Sistemas de magia, gobiernos, religiones o filosofías
- Desglosa mecánicas, creencias, estructuras e implicaciones

## Estructura de una entrada

Cada entrada debería incluir:
1. **Visión general**: resumen rápido e importancia
2. **Descripción**: explicación detallada de los aspectos clave
3. **Historia y contexto**: antecedentes y evolución
4. **Relaciones**: conexiones con otros elementos del mundo
5. **Impacto**: efectos en el resto del mundo

¿Qué elemento concreto de tu mundo te gustaría convertir en una entrada detallada?""",
                ),
            )
        ],
    )


# Entry prompt handlers mapping
ENTRY_PROMPT_HANDLERS = {
    "world-entry": get_world_entry_prompt,
}


def handle_entry_prompt(name: str) -> types.GetPromptResult:
    """Handle entry-related prompt requests.

    Args:
        name: Prompt name

    Returns:
        GetPromptResult for the requested prompt

    Raises:
        ValueError: If prompt name is not recognized
    """
    if name not in ENTRY_PROMPT_HANDLERS:
        raise ValueError(f"Unknown entry prompt: {name}")

    return ENTRY_PROMPT_HANDLERS[name]()
