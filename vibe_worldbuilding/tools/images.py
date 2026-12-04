"""Image generation tools for the Vibe Worldbuilding MCP.

Builds the English prompt for a Markdown file and generates the image with Qwen.
Images are stored in the world's centralized images directory. Tools that save
images made by the client or edit existing ones live in image_files.py.
"""

from pathlib import Path
from typing import Any, Tuple

import mcp.types as types

from ..config import DEFAULT_IMAGE_ASPECT_RATIO, DEFAULT_IMAGE_STYLE
from ..utils.content_parsing import (
    add_frontmatter_to_content,
    extract_frontmatter,
)
from ..utils.image_storage import (
    get_world_visual_style,
    image_path_for_file,
    write_image,
)
from ..utils.path_helpers import resolve_user_path
from ..utils.qwen_images import (
    ImageGenerationError,
    describe_missing_configuration,
    generate_image,
    image_generation_configured,
)
from .image_files import IMAGE_FILE_HANDLERS


async def generate_image_prompt_for_entry(
    arguments: dict[str, Any] | None,
) -> list[types.TextContent]:
    """Generate or update an optimized image prompt for a world entry.

    This tool reads an entry file and helps generate a 2-sentence image prompt
    optimized for AI image generation. If called without image_prompt, it provides
    guidance for the LLM. If called with image_prompt, it saves it to frontmatter.

    Args:
        arguments: Tool arguments containing filepath and optional image_prompt

    Returns:
        List containing prompt guidance or success message
    """
    if not arguments:
        return [types.TextContent(type="text", text="Error: no se han proporcionado argumentos")]

    filepath = arguments.get("filepath", "")
    if not filepath:
        return [types.TextContent(type="text", text="Error: filepath es obligatorio")]

    try:
        # Read the markdown file
        file_path = resolve_user_path(filepath)
        content = _read_markdown_file(file_path)
        
        # Check if we're saving a prompt
        image_prompt = arguments.get("image_prompt", "")
        if image_prompt:
            # Save mode - add image_prompt to frontmatter
            updated_content = add_frontmatter_to_content(content, {"image_prompt": image_prompt})
            
            # Write back to file
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(updated_content)
            
            return [
                types.TextContent(
                    type="text",
                    text=f"Prompt de imagen guardado correctamente en el frontmatter de {filepath}"
                )
            ]
        
        # Generate mode - provide guidance for LLM
        # Extract title and key content elements
        title, description = _extract_content_elements(content)
        
        # Extract existing frontmatter to check for image_prompt
        frontmatter, _ = extract_frontmatter(content)
        
        if "image_prompt" in frontmatter:
            return [
                types.TextContent(
                    type="text",
                    text=f"Esta entrada ya tiene un prompt de imagen en el frontmatter:\n\n{frontmatter['image_prompt']}"
                )
            ]
        
        # Create prompt for LLM to generate image prompt
        prompt = f"""Necesito que crees un prompt de generación de imagen, rico en detalles visuales, para esta entrada del mundo.

Título de la entrada: {title}
Extracto del contenido: {description}

Crea un prompt de imagen de 2 o 3 frases que:
1. Capture la esencia visual y la atmósfera de la entrada
2. Use un lenguaje concreto y descriptivo, con detalles visuales específicos
3. Incluya pistas de estilo (iluminación, ambiente, enfoque artístico, paleta de color)
4. Esté optimizado para generación de imágenes con IA, con una composición clara
5. Tenga unas 30-40 palabras en total

IMPORTANTE:
- **Escribe el prompt en inglés**: se envía tal cual al generador de imágenes, que entiende mejor el inglés
- Céntrate en lo que se puede VER en la imagen
- Incluye detalles atmosféricos (iluminación, clima, hora del día)
- Especifica el estilo artístico (p. ej., cinematográfico, pictórico, fotorrealista)
- Añade detalles de composición (primer plano, plano general, ángulo dramático)
- Evita cualquier texto o escritura dentro de la imagen
- Hazlo evocador y rico en detalles

Ejemplos de elementos de estilo que puedes incluir:

Iluminación y atmósfera:
- "Golden hour lighting", "Dramatic shadows", "Soft diffused light"
- "Misty atmosphere", "Volumetric fog", "Ethereal glow"

Estilos artísticos:
- "Epic fantasy book cover art", "Impressionist painting style"
- "Detailed concept art", "Oil painting technique", "Watercolor style"
- "Photorealistic rendering", "Gothic atmosphere", "Anime art style"

Composición y detalles:
- "Dynamic action pose", "Sweeping vista", "Intimate close-up"
- "Ornate details", "Weathered textures", "Intricate patterns"
- "Cinematic composition", "Low angle shot", "Dramatic framing"

Responde SOLO con el prompt de imagen, nada más."""
        
        return [
            types.TextContent(
                type="text",
                text=prompt
            )
        ]
        
    except FileNotFoundError:
        return [
            types.TextContent(type="text", text=f"Error: no se encuentra el fichero {filepath}")
        ]
    except Exception as e:
        return [
            types.TextContent(type="text", text=f"Error: {str(e)}")
        ]


async def generate_image_from_markdown_file(
    arguments: dict[str, Any] | None,
) -> list[types.TextContent]:
    """Generate an image for a Markdown file with Qwen.

    Uses the image_prompt from frontmatter if available, or extracts content to
    create a basic prompt, then generates and saves the image.

    Args:
        arguments: Tool arguments containing filepath, style, and aspect_ratio

    Returns:
        List containing success message with image details or error message
    """
    if not arguments:
        return [types.TextContent(type="text", text="Error: no se han proporcionado argumentos")]

    filepath = arguments.get("filepath", "")
    aspect_ratio = arguments.get("aspect_ratio", DEFAULT_IMAGE_ASPECT_RATIO)
    skip_optimization = arguments.get("skip_optimization", False)

    if not filepath:
        return [types.TextContent(type="text", text="Error: filepath es obligatorio")]

    if not image_generation_configured():
        return [types.TextContent(type="text", text=f"Error: {describe_missing_configuration()}")]

    try:
        file_path = resolve_user_path(filepath)
        content = _read_markdown_file(file_path)
        prompt = build_image_prompt(file_path, content, arguments.get("style", DEFAULT_IMAGE_STYLE))

        if prompt is None:
            if not skip_optimization:
                return [types.TextContent(type="text", text=_missing_prompt_guidance(filepath))]
            title, description = _extract_content_elements(content)
            style = get_world_visual_style(file_path) or arguments.get("style", DEFAULT_IMAGE_STYLE)
            prompt = _create_image_prompt(style, title, description)

        result = await generate_image(prompt, aspect_ratio)
        image_path = write_image(image_path_for_file(file_path), result.data)

        return [
            types.TextContent(
                type="text",
                text=f"Imagen generada correctamente para {filepath}\nGuardada en: {image_path}\nPrompt usado: {prompt}\nRelación de aspecto: {aspect_ratio}\nModelo: {result.model}",
            )
        ]

    except FileNotFoundError:
        return [
            types.TextContent(type="text", text=f"Error: no se encuentra el fichero {filepath}")
        ]
    except ImageGenerationError as e:
        return [types.TextContent(type="text", text=f"Error al generar la imagen: {e}")]
    except Exception as e:
        return [
            types.TextContent(type="text", text=f"Error al generar la imagen: {str(e)}")
        ]


def build_image_prompt(file_path: Path, content: str, style: str = DEFAULT_IMAGE_STYLE) -> str | None:
    """Return the full English prompt for a file, or None if it has no image_prompt.

    The world's visual style (metadata/visual_style.txt) takes priority over
    the style argument.
    """
    frontmatter, _ = extract_frontmatter(content)
    base_prompt = frontmatter.get("image_prompt")
    if not base_prompt:
        return None
    world_style = get_world_visual_style(file_path)
    if world_style:
        return f"{world_style}, {base_prompt}"
    return f"{style}, {base_prompt}" if style != DEFAULT_IMAGE_STYLE else base_prompt


def _missing_prompt_guidance(filepath: str) -> str:
    return f"""No se ha encontrado un prompt de imagen optimizado para {filepath}.

Para generar una imagen mejor, crea primero un prompt optimizado:

1. Usa la herramienta 'generate_image_prompt_for_entry' con este fichero
2. Sigue las indicaciones para crear un prompt de 2 frases rico en detalles visuales
3. Guarda el prompt en el fichero
4. Después vuelve a ejecutar 'generate_image_from_markdown_file'

Este proceso en dos pasos da imágenes de más calidad y más evocadoras, que capturan la esencia de la entrada.

Si prefieres seguir ahora con un prompt básico, añade el parámetro 'skip_optimization': true"""


def _read_markdown_file(file_path: Path) -> str:
    """Read the content of a markdown file.

    Args:
        file_path: Path to the markdown file

    Returns:
        File content as string

    Raises:
        FileNotFoundError: If file doesn't exist
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _extract_content_elements(content: str) -> Tuple[str, str]:
    """Extract title and key descriptive text from markdown content.

    Args:
        content: Markdown file content

    Returns:
        Tuple of (title, description) - optimized for image generation
    """
    # Extract content without frontmatter
    frontmatter, content_without_frontmatter = extract_frontmatter(content)
    
    lines = content_without_frontmatter.split("\n")
    title = ""
    description_lines = []

    for line in lines:
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.strip() and not line.startswith("#") and not line.startswith("---"):
            description_lines.append(line.strip())
            if len(description_lines) >= 3:  # Allow up to 3 lines for richer context
                break

    # Create description with ~30-35 words for better detail
    description = " ".join(description_lines)
    words = description.split()
    if len(words) > 35:
        description = " ".join(words[:35])
    
    return title, description


def _create_image_prompt(style: str, title: str, description: str) -> str:
    """Create a simple fallback image generation prompt.

    This is only used when no image_prompt exists in frontmatter.
    The preferred approach is to use LLM-generated prompts stored in frontmatter.

    Args:
        style: Art style for the image
        title: Extracted title from content
        description: Extracted description from content

    Returns:
        Simple prompt for image generation
    """
    if title and description:
        prompt = f"{style} of {title}. {description}."
    elif title:
        prompt = f"{style} of {title}."
    elif description:
        prompt = f"{style}. {description}."
    else:
        prompt = f"{style}."
    
    # Clean up any double periods
    return prompt.replace("..", ".")


# Tool router for image operations
IMAGE_HANDLERS = {
    "generate_image_from_markdown_file": generate_image_from_markdown_file,
    "generate_image_prompt_for_entry": generate_image_prompt_for_entry,
    **IMAGE_FILE_HANDLERS,
}


async def handle_image_tool(
    name: str, arguments: dict[str, Any] | None
) -> list[types.TextContent]:
    """Route image tool calls to appropriate handlers.

    Args:
        name: Tool name
        arguments: Tool arguments

    Returns:
        Tool execution result

    Raises:
        ValueError: If tool name is not recognized
    """
    if name not in IMAGE_HANDLERS:
        raise ValueError(f"Unknown image tool: {name}")

    return await IMAGE_HANDLERS[name](arguments)
