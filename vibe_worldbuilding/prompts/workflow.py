"""Workflow and revision prompts for maintaining and improving worlds.

This module contains prompts for consistency checking, entry revision,
and other maintenance activities for existing worldbuilding projects.
"""

import mcp.types as types


def get_consistency_review_prompt() -> types.GetPromptResult:
    """Get the prompt for reviewing world consistency and coherence."""
    return types.GetPromptResult(
        description="Revisar la coherencia del mundo",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Revisión de coherencia del mundo

Vamos a examinar tu mundo en busca de coherencia lógica y cohesión interna, y de áreas que necesiten desarrollo o revisión.

## Áreas que revisar

**Lógica interna**
- ¿Funcionan las reglas de tu mundo de forma coherente?
- ¿Hay contradicciones en cómo operan los sistemas?
- ¿Tienen sentido las relaciones de causa y efecto?

**Coherencia cultural**
- ¿Se desarrollan las sociedades de forma lógica a partir de sus circunstancias?
- ¿Son coherentes internamente los sistemas de creencias y valores?
- ¿Encajan los sistemas económicos y políticos con la realidad del mundo?

**Coherencia temporal**
- ¿Fluye la historia de tu mundo de forma lógica?
- ¿Son razonables los ritmos de avance tecnológico o mágico?
- ¿Tienen los acontecimientos consecuencias adecuadas?

**Lógica geográfica**
- ¿Tienen sentido juntos los climas, los ecosistemas y la geografía?
- ¿Están las rutas comerciales y los asentamientos situados de forma lógica?
- ¿Encajan los recursos naturales con las civilizaciones?

## Proceso de revisión

Comparte los elementos de tu mundo que quieres que revise. Pueden ser:
- Tu documento fundacional
- Taxonomías y sistemas de clasificación
- Entradas concretas o elementos detallados
- Cualquier área en la que intuyas problemas

Te ayudaré a identificar:
1. Incoherencias o contradicciones
2. Áreas que necesitan más desarrollo
3. Oportunidades para reforzar conexiones
4. Propuestas para resolver problemas

¿Qué aspectos de tu mundo quieres revisar?""",
                ),
            )
        ],
    )


def get_entry_revision_prompt() -> types.GetPromptResult:
    """Get the prompt for revising and improving existing entries."""
    return types.GetPromptResult(
        description="Revisar entradas existentes",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Revisar entradas del mundo

Vamos a mejorar y pulir elementos existentes de tu mundo para hacerlos más atractivos, coherentes y detallados.

## Tipos de revisión

**Ampliación y profundidad**
- Añadir detalles o contexto que faltan
- Desarrollar aspectos poco trabajados
- Aumentar la complejidad y los matices

**Correcciones de coherencia**
- Resolver contradicciones con otros elementos
- Ajustarse a las reglas establecidas del mundo
- Asegurar la coherencia lógica

**Mejora y pulido**
- Mejorar la claridad y la legibilidad
- Reforzar los aspectos más interesantes
- Añadir detalles sensoriales y ambientación

**Construcción de conexiones**
- Enlazar con otros elementos del mundo
- Desarrollar relaciones y dependencias
- Crear tensiones o armonías interesantes

## Proceso de revisión

Comparte la entrada o el elemento que quieres revisar. Te ayudaré a:

1. **Identificar** qué se puede mejorar
2. **Proponer** opciones de mejora
3. **Desarrollar** mejoras concretas
4. **Integrar** los cambios con el resto del mundo
5. **Pulir** el resultado final

Puedes compartir:
- Una entrada concreta que quieras mejorar
- Varios elementos relacionados para revisarlos juntos
- Un área en la que sientas que falta algo
- Contenido que no termina de convencerte

¿Qué te gustaría mejorar?""",
                ),
            )
        ],
    )


# Workflow prompt handlers mapping
WORKFLOW_PROMPT_HANDLERS = {
    "consistency-review": get_consistency_review_prompt,
    "entry-revision": get_entry_revision_prompt,
}


def handle_workflow_prompt(name: str) -> types.GetPromptResult:
    """Handle workflow and revision prompt requests.

    Args:
        name: Prompt name

    Returns:
        GetPromptResult for the requested prompt

    Raises:
        ValueError: If prompt name is not recognized
    """
    if name not in WORKFLOW_PROMPT_HANDLERS:
        raise ValueError(f"Unknown workflow prompt: {name}")

    return WORKFLOW_PROMPT_HANDLERS[name]()
