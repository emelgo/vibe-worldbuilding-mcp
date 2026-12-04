# Flujo de trabajo de Vibe Worldbuilding MCP

Este documento describe la secuencia correcta de comandos MCP para construir un mundo completo, desde el concepto hasta la web terminada.

## Flujo completo

### 1. Fundación del mundo
```
instantiate_world
├── world_name: "mi-reino-de-fantasia"
├── world_content: "# Concepto rico del mundo con visión general, conceptos centrales, tono..."
└── base_directory: "./worlds"
```

**Crea:**
- Carpeta del mundo: `mi-reino-de-fantasia-{timestamp}/`
- Estructura básica de carpetas: `overview/`, `entries/`, `images/`, `notes/`, `taxonomies/`
- Fichero de visión general: `overview/world-overview.md`

### 2. Creación de taxonomías (para cada taxonomía)
```
create_taxonomy  (primera llamada, sin custom_guidelines: devuelve el prompt de directrices)
├── world_directory: "./worlds/mi-reino-de-fantasia-{timestamp}"
├── taxonomy_name: "personajes"
└── taxonomy_description: "Las personas, criaturas y entidades de este mundo"

create_taxonomy  (segunda llamada, con las directrices que ha generado el LLM)
├── world_directory: "./worlds/mi-reino-de-fantasia-{timestamp}"
├── taxonomy_name: "personajes"
├── taxonomy_description: "Las personas, criaturas y entidades de este mundo"
└── custom_guidelines: "{directrices generadas en el paso anterior}"
```

**Crea:**
- Visión general de la taxonomía: `taxonomies/personajes-overview.md` (con las directrices personalizadas)
- Carpeta de entradas: `entries/personajes/`

### 3. Creación de entradas (para cada elemento del mundo)
```
create_world_entry
├── world_directory: "./worlds/mi-reino-de-fantasia-{timestamp}"
├── taxonomy: "personajes"
├── entry_name: "La Jinete de Dragones"
└── entry_content: "Descripción detallada del personaje..."
```

**Crea:**
- Fichero de la entrada: `entries/personajes/la-jinete-de-dragones.md`
- **Además:** devuelve un análisis de esbozos para que el LLM identifique entidades mencionadas y las cree con `create_stub_entries`

### 4. Generación de imágenes (opcional)
```
generate_image_from_markdown_file
├── filepath: "./worlds/mi-reino-de-fantasia-{timestamp}/entries/personajes/la-jinete-de-dragones.md"
├── style: "character design"
└── aspect_ratio: "16:9"
```

**Crea:**
- Fichero de imagen: `images/personajes/la-jinete-de-dragones.png`

### 5. Construcción de la web
```
build_static_site
├── world_directory: "./worlds/mi-reino-de-fantasia-{timestamp}"
└── action: "build"
```

**Crea:**
- Web estática completa: carpeta `site/`
- Estructura de navegación con todas las taxonomías y entradas
- Galería con todas las imágenes generadas

## Ejemplo: creación de un mundo completo

Esta es la secuencia completa:

```python
# 1. Crear la fundación del mundo
await handle_world_tool("instantiate_world", {
    "world_name": "reinos-misticos",
    "world_content": "# Los Reinos Místicos\n\n## Visión general\nIslas flotantes en corrientes de aurora mágica...",
    "base_directory": "./test-worlds"
})

# 2. Crear cada taxonomía
taxonomies = [
    {"name": "islas", "description": "Masas de tierra flotantes con propiedades mágicas únicas"},
    {"name": "habitantes", "description": "Personas, criaturas y entidades"},
    {"name": "sistemas_de_magia", "description": "Escuelas y enfoques de la magia"},
    {"name": "artefactos", "description": "Objetos mágicos y reliquias"},
    {"name": "organizaciones", "description": "Grupos, gremios y sociedades"}
]

for taxonomy in taxonomies:
    # Primera llamada: obtener el prompt de directrices
    prompt_result = await handle_taxonomy_tool("create_taxonomy", {
        "world_directory": str(world_directory),
        "taxonomy_name": taxonomy["name"],
        "taxonomy_description": taxonomy["description"]
    })

    # El LLM genera las directrices a partir de prompt_result[0].text
    guidelines = "..."

    # Segunda llamada: crear la taxonomía con las directrices
    await handle_taxonomy_tool("create_taxonomy", {
        "world_directory": str(world_directory),
        "taxonomy_name": taxonomy["name"],
        "taxonomy_description": taxonomy["description"],
        "custom_guidelines": guidelines
    })

# 3. Crear entradas detalladas
await handle_entry_tool("create_world_entry", {
    "world_directory": str(world_directory),
    "taxonomy": "islas",
    "entry_name": "La Academia Flotante",
    "entry_content": "Descripción detallada con referencias a otras entidades..."
})
# La respuesta incluye el análisis de esbozos para las entidades mencionadas

# 4. Generar imágenes (opcional)
await handle_image_tool("generate_image_from_markdown_file", {
    "filepath": f"{world_directory}/entries/islas/la-academia-flotante.md",
    "style": "fantasy architecture",
    "aspect_ratio": "16:9"
})

# 5. Construir la web final
await handle_site_tool("build_static_site", {
    "world_directory": str(world_directory),
    "action": "build"
})
```

## Puntos clave

### Secuencia correcta de comandos
1. **Primero el mundo**: empieza siempre con `instantiate_world`
2. **Después las taxonomías**: usa el proceso en dos llamadas de `create_taxonomy` (prompt → directrices)
3. **Después las entradas**: crea contenido rico con `create_world_entry`
4. **Después las imágenes**: genera elementos visuales si quieres
5. **Al final la web**: construye la web definitiva

### Generación automática de esbozos
- Se ofrece durante `create_world_entry`
- El LLM analiza el contenido e identifica las entidades mencionadas
- Se crean entradas esbozo mínimas para las entidades nuevas
- Respeta las entradas existentes (no las sobrescribe)

### Convenciones de nombres de fichero
- Taxonomías: `taxonomy_name` → `taxonomy-name-overview.md` (los guiones bajos pasan a guiones)
- Entradas: `entry_name` → `entry-name.md` (los espacios pasan a guiones, en minúsculas)
- Imágenes: `entry_name` → `entry-name.png` (igual que el nombre de la entrada)

### Probar el flujo
Usa el test completo para validar todo el proceso:
```bash
# Test del flujo completo (crea un mundo entero)
python tests/test_e2e_comprehensive.py --verbose --skip-images

# Conservar el mundo de prueba para inspeccionarlo
python tests/test_e2e_comprehensive.py --verbose --skip-images
# (sin la opción --cleanup el mundo de prueba se queda para explorarlo)
```

Este test muestra el flujo completo creando un mundo de fantasía con varias taxonomías, entradas detalladas, esbozos generados automáticamente y una web navegable completa.
