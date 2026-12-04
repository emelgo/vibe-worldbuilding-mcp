"""MCP tool schemas for the Vibe Worldbuilding server.

This module contains all the type definitions and input schemas for MCP tools,
organized by functional category for easy maintenance and testing.
"""

import mcp.types as types

# Content Management Tools - REMOVED
# These tools (save_world_content, read_world_content, list_world_files) were redundant
# with Claude Code's built-in Write, Read, and LS/Glob tools.
# Use the built-in file operations instead for better functionality and consistency.


# World Creation Tools
INSTANTIATE_WORLD_SCHEMA = types.Tool(
    name="instantiate_world",
    description="Crea la estructura básica de carpetas para un nuevo proyecto de mundo",
    inputSchema={
        "type": "object",
        "properties": {
            "world_name": {
                "type": "string",
                "description": "Nombre del mundo (se usa para nombrar la carpeta base)",
            },
            "world_content": {
                "type": "string",
                "description": "Contenido de la visión general o fundación del mundo que se guardará",
            },
            "taxonomies": {
                "type": "array",
                "description": "Lista de taxonomías iniciales, cada una con nombre y descripción",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Nombre de la taxonomía",
                        },
                        "description": {
                            "type": "string",
                            "description": "Descripción de cómo se aplica esta taxonomía al mundo",
                        },
                    },
                    "required": ["name", "description"],
                },
                "default": [],
            },
            "base_directory": {
                "type": "string",
                "description": "Carpeta base donde crear el mundo. Por defecto, la variable de entorno VIBE_WORLDBUILDING_DIR o, si no existe, la carpeta actual. Una ruta relativa se toma desde esa carpeta.",
                "default": ".",
            },
            "unique_suffix": {
                "type": "string",
                "description": "Tipo de sufijo único que se añade al nombre de la carpeta del mundo",
                "enum": ["timestamp", "uuid", "short-uuid"],
                "default": "timestamp",
            },
        },
        "required": ["world_name", "world_content"],
    },
)

CREATE_TAXONOMY_WITH_LLM_GUIDELINES_SCHEMA = types.Tool(
    name="create_taxonomy_with_llm_guidelines",
    description="Crea una taxonomía con directrices generadas por el LLM en un flujo simplificado. Úsala siempre en lugar de escribir directrices a mano, para obtener una estructura de contenido flexible y atractiva.",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo (mejor absoluta; si es relativa se busca también en VIBE_WORLDBUILDING_DIR)",
            },
            "taxonomy_name": {
                "type": "string",
                "description": "Nombre de la taxonomía que se va a crear",
            },
            "taxonomy_description": {
                "type": "string",
                "description": "Descripción de cómo se aplica esta taxonomía al mundo",
            },
            "llm_generated_guidelines": {
                "type": "string",
                "description": "Directrices generadas por el LLM en respuesta al prompt (déjalo vacío en la primera llamada para obtener el prompt)",
                "default": "",
            },
        },
        "required": ["world_directory", "taxonomy_name", "taxonomy_description"],
    },
)

# Taxonomy Tools
CREATE_TAXONOMY_SCHEMA = types.Tool(
    name="create_taxonomy",
    description="Crea una taxonomía con directrices generadas por el LLM. IMPORTANTE: usa siempre el flujo LLM primero: llama SIN custom_guidelines para obtener el prompt de directrices flexibles, deja que el LLM genere las directrices y vuelve a llamar con ellas. NO escribas directrices a mano.",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo (mejor absoluta; si es relativa se busca también en VIBE_WORLDBUILDING_DIR)",
            },
            "taxonomy_name": {
                "type": "string",
                "description": "Nombre de la taxonomía que se va a crear",
            },
            "taxonomy_description": {
                "type": "string",
                "description": "Descripción de cómo se aplica esta taxonomía al mundo",
            },
            "custom_guidelines": {
                "type": "string",
                "description": "Directrices generadas por el LLM a partir del prompt de directrices flexibles (OBLIGATORIO: déjalo vacío en la primera llamada para obtener el prompt y pasa la respuesta del LLM en la segunda)",
                "default": "",
            },
        },
        "required": ["world_directory", "taxonomy_name", "taxonomy_description"],
    },
)


# Entry Tools
CREATE_WORLD_ENTRY_SCHEMA = types.Tool(
    name="create_world_entry",
    description="Crea una entrada detallada para un elemento concreto del mundo dentro de una taxonomía. Llama sin entry_content para obtener el contexto del mundo y vuelve a llamar con el contenido para crear la entrada.",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo (mejor absoluta; si es relativa se busca también en VIBE_WORLDBUILDING_DIR)",
            },
            "taxonomy": {
                "type": "string",
                "description": "Nombre de la taxonomía a la que pertenece la entrada",
            },
            "entry_name": {
                "type": "string",
                "description": "Nombre de la entrada que se va a crear",
            },
            "entry_content": {
                "type": "string",
                "description": "Contenido Markdown de la entrada (opcional: omítelo para obtener antes el contexto del mundo)",
                "default": "",
            },
        },
        "required": ["world_directory", "taxonomy", "entry_name"],
    },
)

# IDENTIFY_STUB_CANDIDATES_SCHEMA - REMOVED
# This tool was redundant - stub analysis is already built into create_world_entry

CREATE_STUB_ENTRIES_SCHEMA = types.Tool(
    name="create_stub_entries",
    description="Crea varias entradas esbozo a partir del análisis del LLM",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo (mejor absoluta; si es relativa se busca también en VIBE_WORLDBUILDING_DIR)",
            },
            "stub_entries": {
                "type": "array",
                "description": "Lista de entradas esbozo que se van a crear",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Nombre de la entidad",
                        },
                        "taxonomy": {
                            "type": "string",
                            "description": "Taxonomía en la que se colocará la entrada",
                        },
                        "description": {
                            "type": "string",
                            "description": "Descripción de 1 o 2 frases",
                        },
                        "create_taxonomy": {
                            "type": "boolean",
                            "description": "Si se debe crear la taxonomía cuando no exista",
                            "default": False,
                        },
                    },
                    "required": ["name", "taxonomy", "description"],
                },
            },
        },
        "required": ["world_directory", "stub_entries"],
    },
)

# ADD_FRONTMATTER_TO_ENTRIES_SCHEMA - REMOVED
# This tool conflicted with LLM-first design principles.
# Use generate_entry_descriptions + apply_entry_descriptions workflow instead.

GENERATE_ENTRY_DESCRIPTIONS_SCHEMA = types.Tool(
    name="generate_entry_descriptions",
    description="Presenta el contenido de las entradas al LLM cliente para que genere descripciones",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo (mejor absoluta; si es relativa se busca también en VIBE_WORLDBUILDING_DIR)",
            }
        },
        "required": ["world_directory"],
    },
)

ADD_ENTRY_FRONTMATTER_SCHEMA = types.Tool(
    name="add_entry_frontmatter",
    description="Aplica las descripciones generadas al frontmatter de las entradas",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo (mejor absoluta; si es relativa se busca también en VIBE_WORLDBUILDING_DIR)",
            },
            "entry_descriptions": {
                "type": "array",
                "description": "Lista de descripciones de entradas que se aplicarán",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Nombre de la entrada",
                        },
                        "description": {
                            "type": "string",
                            "description": "Descripción generada para la entrada",
                        },
                    },
                    "required": ["name", "description"],
                },
            },
        },
        "required": ["world_directory", "entry_descriptions"],
    },
)

ANALYZE_WORLD_CONSISTENCY_SCHEMA = types.Tool(
    name="analyze_world_consistency",
    description="Analiza varias entradas del mundo en busca de problemas de coherencia y oportunidades de mejora",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo (mejor absoluta; si es relativa se busca también en VIBE_WORLDBUILDING_DIR)",
            },
            "entry_count": {
                "type": "number",
                "description": "Número de entradas que se analizarán (por defecto: 15)",
                "default": 15,
            },
        },
        "required": ["world_directory"],
    },
)


# Image Generation Tools
GENERATE_IMAGE_FROM_MARKDOWN_FILE_SCHEMA = types.Tool(
    name="generate_image_from_markdown_file",
    description="Genera con Qwen la imagen de un fichero Markdown (necesita DASHSCOPE_API_KEY: clave del Token Plan o de pago por uso). Usa el image_prompt del frontmatter; créalo antes con generate_image_prompt_for_entry. Si no hay clave pero el cliente sabe generar imágenes, genera la imagen con ese prompt y guárdala con save_image_for_entry.",
    inputSchema={
        "type": "object",
        "properties": {
            "filepath": {
                "type": "string",
                "description": "Ruta al fichero Markdown para el que se generará la imagen",
            },
            "style": {
                "type": "string",
                "description": "Estilo artístico de la imagen, preferiblemente en inglés porque se envía al generador. Ejemplos: 'epic fantasy book cover art', 'impressionist painting', 'detailed concept art', 'photorealistic', 'watercolor style', 'anime art style' (por defecto: fantasy illustration)",
                "default": "fantasy illustration",
            },
            "aspect_ratio": {
                "type": "string",
                "description": "Relación de aspecto de la imagen generada",
                "enum": ["1:1", "16:9", "9:16", "3:4", "4:3"],
                "default": "1:1",
            },
            "skip_optimization": {
                "type": "boolean",
                "description": "Genera con un prompt básico sacado del contenido si el fichero no tiene image_prompt",
                "default": False,
            },
        },
        "required": ["filepath"],
    },
)

SAVE_IMAGE_FOR_ENTRY_SCHEMA = types.Tool(
    name="save_image_for_entry",
    description="Guarda como imagen de un fichero Markdown del mundo una imagen generada por el cliente (por ejemplo, con su propia herramienta de imágenes). Pásala como ruta de fichero, URL o base64; se guarda en images/<taxonomía>/<entrada>.png, donde la busca la web. Usa el prompt de generate_image_prompt_for_entry para generarla.",
    inputSchema={
        "type": "object",
        "properties": {
            "filepath": {
                "type": "string",
                "description": "Ruta al fichero Markdown de la entrada (o de la visión general) al que pertenece la imagen",
            },
            "image_path": {
                "type": "string",
                "description": "Ruta a la imagen en disco. Con Docker tiene que estar dentro de la carpeta de mundos montada",
            },
            "image_url": {
                "type": "string",
                "description": "URL http(s) desde la que descargar la imagen",
            },
            "image_base64": {
                "type": "string",
                "description": "Imagen en base64, con o sin el prefijo data:image/...;base64,",
            },
            "image_name": {
                "type": "string",
                "description": "Nombre del fichero sin extensión, si no debe llamarse como el Markdown. Para la visión general: world-overview-header, world-overview-atmosphere, world-overview-concept o favicon",
            },
        },
        "required": ["filepath"],
    },
)

EDIT_IMAGE_SCHEMA = types.Tool(
    name="edit_image",
    description="Crea con Qwen una nueva versión de una imagen del mundo siguiendo una instrucción (necesita DASHSCOPE_API_KEY). Por defecto guarda el resultado como copia (<nombre>-v2.png) y conserva el original.",
    inputSchema={
        "type": "object",
        "properties": {
            "image_path": {
                "type": "string",
                "description": "Ruta a la imagen, o al fichero Markdown de la entrada cuya imagen se quiere editar",
            },
            "instruction": {
                "type": "string",
                "description": "Qué cambiar, en inglés porque se envía tal cual al generador. Ejemplo: 'make it night time, with torches lit along the walls'",
            },
            "replace": {
                "type": "boolean",
                "description": "Sustituye la imagen original en lugar de guardar una copia",
                "default": False,
            },
            "aspect_ratio": {
                "type": "string",
                "description": "Relación de aspecto del resultado (por defecto, la que elija el modelo)",
                "enum": ["1:1", "16:9", "9:16", "3:4", "4:3"],
            },
        },
        "required": ["image_path", "instruction"],
    },
)

GENERATE_IMAGE_PROMPT_FOR_ENTRY_SCHEMA = types.Tool(
    name="generate_image_prompt_for_entry",
    description="Genera o guarda un prompt de imagen optimizado de 2 frases para una entrada del mundo. Llama sin image_prompt para obtener las indicaciones para el LLM y después con image_prompt para guardarlo.",
    inputSchema={
        "type": "object",
        "properties": {
            "filepath": {
                "type": "string",
                "description": "Ruta al fichero Markdown",
            },
            "image_prompt": {
                "type": "string",
                "description": "Prompt de imagen de 2 frases que se guardará (opcional: omítelo para obtener las indicaciones de generación)",
                "default": "",
            },
        },
        "required": ["filepath"],
    },
)


# Site Generation Tools
BUILD_STATIC_SITE_SCHEMA = types.Tool(
    name="build_static_site",
    description="Construye una web estática para un mundo concreto y la guarda dentro de la carpeta del mundo",
    inputSchema={
        "type": "object",
        "properties": {
            "world_directory": {
                "type": "string",
                "description": "Ruta a la carpeta del mundo para el que se construirá la web",
            },
            "action": {
                "type": "string",
                "description": "Acción: 'build' genera los ficheros estáticos, 'dev' arranca el servidor de desarrollo y 'preview' muestra la web ya construida",
                "enum": ["build", "dev", "preview"],
                "default": "build",
            },
            "site_dir": {
                "type": "string",
                "description": "Nombre de la carpeta, dentro del mundo, donde se guardan los ficheros construidos (por defecto: site)",
                "default": "site",
            },
        },
        "required": ["world_directory"],
    },
)


# Organized tool collections for easy access

WORLD_TOOLS = [
    INSTANTIATE_WORLD_SCHEMA,
]

TAXONOMY_TOOLS = [
    CREATE_TAXONOMY_SCHEMA,
    CREATE_TAXONOMY_WITH_LLM_GUIDELINES_SCHEMA,
]

ENTRY_TOOLS = [
    CREATE_WORLD_ENTRY_SCHEMA,
    CREATE_STUB_ENTRIES_SCHEMA,
    GENERATE_ENTRY_DESCRIPTIONS_SCHEMA,
    ADD_ENTRY_FRONTMATTER_SCHEMA,
    ANALYZE_WORLD_CONSISTENCY_SCHEMA,
]

IMAGE_TOOLS = [
    GENERATE_IMAGE_FROM_MARKDOWN_FILE_SCHEMA,
    GENERATE_IMAGE_PROMPT_FOR_ENTRY_SCHEMA,
    SAVE_IMAGE_FOR_ENTRY_SCHEMA,
    EDIT_IMAGE_SCHEMA,
]

SITE_TOOLS = [
    BUILD_STATIC_SITE_SCHEMA,
]

# Complete tool list. Image tools are always listed: the prompt and save tools
# work without any key, and the generation tools explain how to configure Qwen.
ALL_TOOLS = WORLD_TOOLS + TAXONOMY_TOOLS + ENTRY_TOOLS + IMAGE_TOOLS + SITE_TOOLS


def get_all_tools() -> list[types.Tool]:
    """Get all tool schemas.

    Returns:
        List of all tool schemas
    """
    return ALL_TOOLS.copy()


def get_tools_by_category(category: str) -> list[types.Tool]:
    """Get tool schemas by category.

    Args:
        category: Tool category ("content", "world", "taxonomy", "entry", "image", "site")

    Returns:
        List of tool schemas for the specified category

    Raises:
        ValueError: If category is not recognized
    """
    category_map = {
        "world": WORLD_TOOLS,
        "taxonomy": TAXONOMY_TOOLS,
        "entry": ENTRY_TOOLS,
        "image": IMAGE_TOOLS,
        "site": SITE_TOOLS,
    }

    if category not in category_map:
        raise ValueError(
            f"Unknown category: {category}. Valid categories: {list(category_map.keys())}"
        )

    return category_map[category]
