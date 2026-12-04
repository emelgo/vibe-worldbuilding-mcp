"""Taxonomy-related prompts for classification systems.

This module contains prompts specifically for creating and working with
taxonomies - the classification systems that organize world elements.
"""

import mcp.types as types


def get_taxonomy_prompt() -> types.GetPromptResult:
    """Get the prompt for creating classification systems and taxonomies."""
    return types.GetPromptResult(
        description="Crear sistemas de clasificación",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Crear taxonomías del mundo

Las taxonomías ayudan a organizar y clasificar los elementos de tu mundo, creando marcos sistemáticos que garantizan la coherencia e inspiran nuevas ideas.

## Tipos de taxonomías a considerar

**Sistemas sociales y culturales**
- Tipos y estructuras de gobierno
- Clases sociales o castas
- Grupos culturales y etnias
- Profesiones y roles

**Sistemas mágicos y tecnológicos**
- Escuelas o tipos de magia
- Categorías tecnológicas y niveles de desarrollo
- Fuentes de energía y sus aplicaciones

**Biológicas y ecológicas**
- Especies y subespecies
- Ecosistemas y biomas
- Relaciones evolutivas

**Geográficas y espaciales**
- Tipos de región y climas
- Categorías de asentamiento
- Estilos arquitectónicos

**Temporales e históricas**
- Clasificación de eras
- Tipos y escalas de acontecimientos
- Sistemas de calendario

## Crear tu taxonomía

Elige una categoría importante para tu mundo y crearemos una clasificación sistemática. Incluirá:
1. Categorías y subcategorías claras
2. Rasgos definitorios de cada tipo
3. Ejemplos de cada categoría
4. Relaciones entre categorías

¿Qué tipo de sistema de clasificación te interesa más para tu mundo?""",
                ),
            )
        ],
    )


# Taxonomy prompt handlers mapping
TAXONOMY_PROMPT_HANDLERS = {
    "taxonomy": get_taxonomy_prompt,
}


def handle_taxonomy_prompt(name: str) -> types.GetPromptResult:
    """Handle taxonomy-related prompt requests.

    Args:
        name: Prompt name

    Returns:
        GetPromptResult for the requested prompt

    Raises:
        ValueError: If prompt name is not recognized
    """
    if name not in TAXONOMY_PROMPT_HANDLERS:
        raise ValueError(f"Unknown taxonomy prompt: {name}")

    return TAXONOMY_PROMPT_HANDLERS[name]()
