"""Image generation tools for the Vibe Worldbuilding MCP.

This module handles image generation from markdown content using the FAL API.
Images are automatically organized in the world's centralized images directory.
"""

from pathlib import Path
from typing import Any, Tuple

import mcp.types as types

from ..config import (
    DEFAULT_IMAGE_ASPECT_RATIO,
    DEFAULT_IMAGE_STYLE,
    FAL_API_KEY,
    FAL_API_URL,
    FAL_AVAILABLE,
    IMAGE_EXTENSION,
    MAX_DESCRIPTION_LINES,
)
from ..utils.content_parsing import (
    add_frontmatter_to_content,
    extract_frontmatter,
)
from ..utils.path_helpers import resolve_user_path

if FAL_AVAILABLE:
    import requests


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
    """Generate an image from a markdown file using FAL Imagen4 API.

    Reads a markdown file, uses the image_prompt from frontmatter if available,
    or extracts content to create a prompt, then generates and saves the image.

    Args:
        arguments: Tool arguments containing filepath, style, and aspect_ratio

    Returns:
        List containing success message with image details or error message
    """
    # Validate dependencies and arguments
    if not FAL_AVAILABLE:
        return [
            types.TextContent(
                type="text",
                text="Error: la librería requests no está disponible. Instálala con: pip install requests",
            )
        ]

    if not arguments:
        return [types.TextContent(type="text", text="Error: no se han proporcionado argumentos")]

    filepath = arguments.get("filepath", "")
    style = arguments.get("style", DEFAULT_IMAGE_STYLE)
    aspect_ratio = arguments.get("aspect_ratio", DEFAULT_IMAGE_ASPECT_RATIO)
    skip_optimization = arguments.get("skip_optimization", False)

    if not filepath:
        return [types.TextContent(type="text", text="Error: filepath es obligatorio")]

    if not FAL_API_KEY:
        return [
            types.TextContent(
                type="text", text="Error: la variable de entorno FAL_KEY no está definida"
            )
        ]

    try:
        # Read and analyze the markdown file
        file_path = resolve_user_path(filepath)
        content = _read_markdown_file(file_path)
        
        # Get world-level visual style if available - this always takes priority
        world_style = _get_world_visual_style(file_path)
        if world_style:
            # Use world-level style instead of parameter
            style = world_style
        
        # Check for image_prompt in frontmatter first
        frontmatter, _ = extract_frontmatter(content)
        
        if "image_prompt" in frontmatter and frontmatter["image_prompt"]:
            # Use the LLM-generated prompt from frontmatter
            base_prompt = frontmatter["image_prompt"]
            # Use world style if available, otherwise use provided style
            if world_style:
                prompt = f"{world_style}, {base_prompt}"
            else:
                prompt = f"{style}, {base_prompt}" if style != DEFAULT_IMAGE_STYLE else base_prompt
        else:
            # No image_prompt in frontmatter
            if not skip_optimization:
                # Return guidance for creating an optimized prompt
                return [
                    types.TextContent(
                        type="text",
                        text=f"""No se ha encontrado un prompt de imagen optimizado para {filepath}.

Para generar una imagen mejor, crea primero un prompt optimizado:

1. Usa la herramienta 'generate_image_prompt_for_entry' con este fichero
2. Sigue las indicaciones para crear un prompt de 2 frases rico en detalles visuales
3. Guarda el prompt en el fichero
4. Después vuelve a ejecutar 'generate_image_from_markdown_file'

Este proceso en dos pasos da imágenes de más calidad y más evocadoras, que capturan la esencia de la entrada.

Si prefieres seguir ahora con un prompt básico, añade el parámetro 'skip_optimization': true"""
                    )
                ]
            else:
                # Fall back to extracting from content
                title, description = _extract_content_elements(content)
                # Use world style if available, otherwise use provided style
                effective_style = world_style if world_style else style
                prompt = _create_image_prompt(effective_style, title, description)

        # Generate image via FAL API
        image_data = await _generate_image_via_fal(prompt, aspect_ratio)

        # Save image to organized directory structure
        image_path = _save_image_to_world_structure(file_path, image_data)

        # Create success response
        seed_info = (
            f"Seed: {image_data.get('seed', 'unknown')}" if "seed" in image_data else ""
        )

        return [
            types.TextContent(
                type="text",
                text=f"Imagen generada correctamente para {filepath}\nGuardada en: {image_path}\nPrompt usado: {prompt}\nRelación de aspecto: {aspect_ratio}\n{seed_info}",
            )
        ]

    except FileNotFoundError:
        return [
            types.TextContent(type="text", text=f"Error: no se encuentra el fichero {filepath}")
        ]
    except Exception as e:
        return [
            types.TextContent(type="text", text=f"Error al generar la imagen: {str(e)}")
        ]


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


async def _generate_image_via_fal(prompt: str, aspect_ratio: str) -> dict:
    """Generate an image using the FAL API.

    Args:
        prompt: Image generation prompt
        aspect_ratio: Desired aspect ratio

    Returns:
        API response data including image URL and metadata

    Raises:
        Exception: If API request fails or returns no images
    """
    headers = {
        "Authorization": f"Key {FAL_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {"prompt": prompt, "aspect_ratio": aspect_ratio, "num_images": 1}

    response = requests.post(FAL_API_URL, headers=headers, json=payload)

    if response.status_code != 200:
        raise Exception(
            f"FAL API request failed with status {response.status_code}: {response.text}"
        )

    result = response.json()

    if "images" not in result or not result["images"]:
        raise Exception("No images returned from FAL API")

    # Download the image data
    image_url = result["images"][0]["url"]
    image_response = requests.get(image_url)

    if image_response.status_code != 200:
        raise Exception(f"Failed to download image from {image_url}")

    # Add image data to result
    result["image_data"] = image_response.content

    return result


def _save_image_to_world_structure(file_path: Path, image_data: dict) -> Path:
    """Save the generated image to the world's organized directory structure.

    Args:
        file_path: Path to the source markdown file
        image_data: Image data and metadata from API

    Returns:
        Path where the image was saved
    """
    # Find the world root directory
    world_root = _find_world_root(file_path)

    # Create centralized images directory
    images_dir = world_root / "images"
    images_dir.mkdir(exist_ok=True)

    # Determine category from file path for organization
    category = _extract_category_from_path(file_path)

    # Create final image path
    if category:
        category_dir = images_dir / category
        category_dir.mkdir(exist_ok=True)
        image_filename = f"{file_path.stem}{IMAGE_EXTENSION}"
        image_path = category_dir / image_filename
    else:
        image_filename = f"{file_path.stem}{IMAGE_EXTENSION}"
        image_path = images_dir / image_filename

    # Save the image
    with open(image_path, "wb") as f:
        f.write(image_data["image_data"])

    return image_path


def _find_world_root(file_path: Path) -> Path:
    """Find the world root directory by looking for README.md and overview folder.

    Args:
        file_path: Path to a file within the world

    Returns:
        Path to the world root directory
    """
    current = file_path if file_path.is_dir() else file_path.parent

    while current != current.parent:
        if (current / "README.md").exists() and (current / "overview").exists():
            return current
        current = current.parent

    # Fallback to file's parent directory if world root not found
    return file_path.parent


def _extract_category_from_path(file_path: Path) -> str:
    """Extract category from file path for image organization.

    Args:
        file_path: Path to the source file

    Returns:
        Category name or empty string if no category found
    """
    file_path_str = str(file_path)

    if "/entries/" in file_path_str:
        path_parts = file_path_str.split("/entries/")
        if len(path_parts) > 1:
            category_part = path_parts[1].split("/")[0]
            return category_part

    return ""


def _get_world_visual_style(file_path: Path) -> str:
    """Get the stored visual style for this world.

    Args:
        file_path: Path to a file within the world

    Returns:
        Visual style string, or empty string if not found
    """
    try:
        # Find the world root directory
        world_root = _find_world_root(file_path)
        
        # Look for the stored visual style
        style_file = world_root / "metadata" / "visual_style.txt"
        
        if style_file.exists():
            with open(style_file, "r", encoding="utf-8") as f:
                return f.read().strip()
    except Exception:
        pass  # Silently fail and use default style
    
    return ""


# Tool router for image operations
IMAGE_HANDLERS = {
    "generate_image_from_markdown_file": generate_image_from_markdown_file,
    "generate_image_prompt_for_entry": generate_image_prompt_for_entry,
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
