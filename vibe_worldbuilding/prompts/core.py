"""Core worldbuilding prompts for starting and continuing projects.

This module contains prompts for fundamental worldbuilding activities like
starting new projects, continuing existing work, and establishing foundations.
"""

import mcp.types as types


def get_start_worldbuilding_prompt() -> types.GetPromptResult:
    """Get the prompt for starting a new worldbuilding project."""
    return types.GetPromptResult(
        description="Empezar un nuevo proyecto de mundo",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Empezar un nuevo mundo

¡Bienvenido al worldbuilding! Vamos a crear algo increíble juntos.

## ¿De qué trata tu mundo?

Piensa en el concepto central que hace único a tu mundo. Puede ser:
- Un sistema mágico o tecnológico central
- Una ley o propiedad física única
- Una estructura social interesante
- Un acontecimiento histórico fascinante
- Un conflicto o una tensión que atrape

Tómate tu tiempo para describir tu idea inicial. No te preocupes aún por los detalles: los desarrollaremos juntos.

¿Qué te atrae de este concepto de mundo? ¿Qué te entusiasma de explorarlo más a fondo?""",
                ),
            )
        ],
    )


def get_continue_worldbuilding_prompt() -> types.GetPromptResult:
    """Get the prompt for continuing work on an existing world."""
    return types.GetPromptResult(
        description="Retomar el trabajo en un mundo existente",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Continuar tu mundo

¡Bienvenido de nuevo a tu proyecto de worldbuilding!

## Dónde lo dejamos

Para entender en qué punto está el desarrollo de tu mundo, cuéntame:

1. **¿En qué mundo estás trabajando?** (Un breve recordatorio del concepto central)
2. **¿Qué has desarrollado hasta ahora?** (Visión general, taxonomías, entradas concretas)
3. **¿En qué te gustaría centrarte hoy?** (Áreas nuevas, mejoras, revisiones de coherencia)

También puedes pegar cualquier contenido existente que quieras que revise o amplíe.

¿Qué aspecto de tu mundo te llama hoy?""",
                ),
            )
        ],
    )


def get_world_foundation_prompt() -> types.GetPromptResult:
    """Get the prompt for developing core world concepts and foundations."""
    return types.GetPromptResult(
        description="Desarrollar los conceptos básicos del mundo",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Construir los cimientos de tu mundo

Vamos a establecer los aspectos fundamentales de tu mundo sobre los que se construirá todo lo demás.

## Preguntas clave que explorar

**El concepto central**
- ¿Qué hace que tu mundo sea único e interesante?
- ¿Cuál es la «gran idea» que impulsa todo lo demás?

**Realidad física**
- ¿Cómo funcionan las leyes básicas de la física, la magia o la tecnología?
- ¿Qué fuerzas fundamentales moldean la vida cotidiana?

**Escala y alcance**
- ¿Es un único lugar, un planeta, una galaxia o un multiverso?
- ¿Qué periodo o periodos abarca tu mundo?

**Tono y temas**
- ¿Qué sensaciones debería transmitir tu mundo?
- ¿Qué preguntas o temas quieres explorar?

## Crear tu documento fundacional

Trabajaremos juntos para crear un documento fundacional que recoja:
1. La presentación de tu mundo en una o dos frases
2. Las mecánicas y sistemas centrales
3. Los temas y el tono principales
4. El alcance y los límites

¿Por qué aspecto te gustaría empezar?""",
                ),
            )
        ],
    )


def get_workflow_prompt() -> types.GetPromptResult:
    """Get the prompt for worldbuilding process guidance."""
    return types.GetPromptResult(
        description="Guía del proceso de worldbuilding",
        messages=[
            types.PromptMessage(
                role="user",
                content=types.TextContent(
                    type="text",
                    text="""# Guía del flujo de worldbuilding

Este es un enfoque sistemático para construir mundos de ficción ricos y coherentes:

## Fase 1: Cimientos (empieza aquí)
1. **Concepto central**: ¿qué hace único a tu mundo?
2. **Definición del alcance**: ¿cómo de grande es tu mundo?
3. **Tono y temas**: ¿qué sensaciones e ideas lo mueven?
4. **Reglas básicas**: ¿cómo funcionan los sistemas fundamentales?

## Fase 2: Estructura (construye el armazón)
1. **Crear taxonomías**: sistemas de clasificación para los elementos principales
2. **Trazar relaciones**: ¿cómo interactúan los sistemas?
3. **Fijar restricciones**: ¿cuáles son los límites?
4. **Marco cronológico**: periodos o acontecimientos históricos clave

## Fase 3: Desarrollo (rellena los detalles)
1. **Elementos prioritarios**: desarrolla primero las piezas más importantes
2. **Construcción por grupos**: crea conjuntos de contenido relacionado
3. **Capas de detalle**: añade profundidad poco a poco
4. **Tejido de conexiones**: enlaza los elementos entre sí

## Fase 4: Pulido (refina y perfecciona)
1. **Revisión de coherencia**: busca contradicciones
2. **Análisis de huecos**: encuentra las áreas que necesitan desarrollo
3. **Mejora**: perfecciona el contenido existente
4. **Prueba**: usa tu mundo en historias o escenarios

## Buenas prácticas

**Calidad antes que cantidad**
- Mejor pocos elementos bien desarrollados
- Un desarrollo profundo crea conexiones más interesantes

**Crecimiento orgánico**
- Deja que tu mundo evolucione de forma natural
- Sigue tus intereses y tu curiosidad

**Revisión periódica**
- Comprueba la coherencia de vez en cuando
- Actualiza el contenido antiguo a medida que el mundo crece

**Documentación**
- Lleva un buen registro de lo que has creado
- Usa una organización y unos nombres claros

¿En qué punto del proceso estás y qué te ayudaría a avanzar?""",
                ),
            )
        ],
    )


# Core prompt handlers mapping
CORE_PROMPT_HANDLERS = {
    "start-worldbuilding": get_start_worldbuilding_prompt,
    "continue-worldbuilding": get_continue_worldbuilding_prompt,
    "world-foundation": get_world_foundation_prompt,
    "workflow": get_workflow_prompt,
}


def handle_core_prompt(name: str) -> types.GetPromptResult:
    """Handle core worldbuilding prompt requests.

    Args:
        name: Prompt name

    Returns:
        GetPromptResult for the requested prompt

    Raises:
        ValueError: If prompt name is not recognized
    """
    if name not in CORE_PROMPT_HANDLERS:
        raise ValueError(f"Unknown core prompt: {name}")

    return CORE_PROMPT_HANDLERS[name]()
