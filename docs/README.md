# Vibe Worldbuilding MCP

Un servidor Model Context Protocol (MCP) para crear mundos de ficción detallados con Claude, con generación automática de imágenes.

## Visión general

Este MCP te ayuda a construir mundos de ficción ricos y coherentes con un enfoque estructurado del worldbuilding. Aprovecha las capacidades de Claude para ayudarte a desarrollar conceptos, explorar detalles y mantener la coherencia. También puede generar imágenes que representen visualmente los elementos de tu mundo con la API Imagen de Google.

Todo el texto que genera el servidor (prompts, plantillas, mensajes y la web) está en español. El estilo visual y los prompts de imagen se piden en inglés, porque se envían tal cual al generador de imágenes. Los nombres de herramientas, parámetros y ficheros se mantienen en inglés.

## Funciones

- **Prompts de worldbuilding estructurados**: flujos guiados para desarrollar distintos aspectos de tu mundo
- **Gestión de contenido**: guarda, lee y organiza tu contenido de worldbuilding en ficheros Markdown
- **Generación automática de esbozos**: identifica y crea automáticamente entradas esbozo para las entidades mencionadas en tu contenido
- **Generación de imágenes**: crea representaciones visuales de los elementos de tu mundo con Google Imagen
- **Generación de webs estáticas**: construye webs atractivas a partir de tu contenido con Astro
- **Herramientas de coherencia**: revisa y mantén la coherencia entre los elementos de tu mundo
- **Flujo flexible**: sirve tanto para proyectos nuevos como para continuar trabajos existentes

## Instalación

### Requisitos previos

- Python 3.8 o superior
- La herramienta de línea de comandos de MCP
- Opcional: una clave de Qwen (Alibaba Cloud Model Studio, Token Plan o pago por uso) para que el servidor genere imágenes

### Configuración

1. **Instala la CLI de MCP**:
   ```bash
   pip install mcp
   ```

2. **Instala las dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Opcional: consigue una clave de Qwen** en Alibaba Cloud Model Studio. Sirve la del Token Plan (empieza por `sk-sp-`) o una de pago por uso. Las dos se usan por defecto en la región de Singapur.

4. **Instala Vibe Worldbuilding MCP**:
   ```bash
   cd /ruta/a/vibe-worldbuilder
   mcp install vibe_worldbuilding_server.py -v DASHSCOPE_API_KEY=tu_clave_de_qwen
   ```

   La opción `-v` define la variable de entorno necesaria para generar imágenes. Sin clave, el servidor no genera imágenes, pero puedes guardar las que genere tu cliente con `save_image_for_entry`, o trabajar sin imágenes:
   ```bash
   mcp install vibe_worldbuilding_server.py
   ```

### Modo de desarrollo

Para probar el MCP en modo de desarrollo:
```bash
mcp dev vibe_worldbuilding_server.py -v DASHSCOPE_API_KEY=tu_clave_de_qwen
```

### Configuración de un cliente MCP

El servidor funciona con cualquier cliente MCP (Claude Desktop, Claude Code, Gemini CLI, Codex, VS Code con Copilot...). Por ejemplo, para Claude Desktop añade esta configuración a tu fichero `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "vibe-worldbuilding": {
      "command": "python",
      "args": ["/ruta/a/vibe-worldbuilder/vibe_worldbuilding_server.py"],
      "env": {
        "DASHSCOPE_API_KEY": "tu_clave_de_qwen"
      }
    }
  }
}
```

**Importante**: sustituye `/ruta/a/vibe-worldbuilder/` por la ruta absoluta real de tu carpeta vibe-worldbuilder, y `tu_clave_de_qwen` por tu clave de Qwen (o quita el bloque `env` si no quieres que el servidor genere imágenes). Otros clientes usan el mismo esquema de `command`, `args` y `env`; el README principal tiene ejemplos para Gemini CLI y Codex.

El fichero de configuración suele estar en:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

Después de añadir la configuración, reinicia Claude Desktop para que cargue el servidor MCP.

## Cómo usarlo

El MCP ofrece varios prompts para guiar tu proceso de worldbuilding:

### Prompts disponibles

- **start-worldbuilding**: empezar un nuevo proyecto de mundo
- **continue-worldbuilding**: retomar el trabajo en un mundo existente
- **world-foundation**: desarrollar los conceptos centrales de tu mundo
- **taxonomy**: crear sistemas de clasificación para los elementos del mundo
- **world-entry**: crear entradas detalladas de elementos concretos
- **consistency-review**: revisar la coherencia lógica
- **entry-revision**: revisar y mejorar entradas existentes
- **workflow**: obtener orientación sobre el proceso completo

### Herramientas disponibles

- **instantiate_world**: crea la estructura completa de un proyecto de mundo en una carpeta con nombre único
- **create_taxonomy**: crea una taxonomía con directrices generadas por el LLM (primera llamada sin directrices para obtener el prompt, segunda con ellas)
- **create_taxonomy_with_llm_guidelines**: versión simplificada del mismo flujo en dos llamadas
- **create_world_entry**: crea entradas dentro de las taxonomías que usan automáticamente el contexto de la taxonomía
- **create_stub_entries**: crea varias entradas esbozo a partir del análisis del LLM
- **generate_entry_descriptions**: presenta las entradas al LLM para que genere sus descripciones
- **add_entry_frontmatter**: aplica las descripciones generadas al frontmatter de las entradas
- **analyze_world_consistency**: analiza varias entradas en busca de problemas de coherencia
- **generate_image_prompt_for_entry**: genera o guarda un prompt de imagen optimizado para una entrada (no necesita clave)
- **generate_image_from_markdown_file**: genera con Qwen la imagen de un fichero Markdown (necesita `DASHSCOPE_API_KEY`)
- **edit_image**: crea con Qwen una versión nueva de una imagen siguiendo una instrucción; por defecto la guarda como copia (necesita `DASHSCOPE_API_KEY`)
- **save_image_for_entry**: guarda como imagen de una entrada una imagen generada por el cliente, pasada como ruta, URL o base64 (no necesita clave)
- **build_static_site**: genera una web estática a partir de tu contenido de worldbuilding

## Generación de imágenes

Hay dos formas de conseguir imágenes: que las genere el servidor con Qwen (si `DASHSCOPE_API_KEY` está definida) o que las genere tu cliente y el servidor las guarde. Para que las genere el servidor, después de crear un fichero Markdown para una entrada, una taxonomía u otro elemento:

1. Usa la herramienta `generate_image_from_markdown_file` con la ruta de tu fichero Markdown
2. La herramienta:
   - Lee el contenido del fichero Markdown
   - Usa el `image_prompt` del frontmatter (créalo antes con `generate_image_prompt_for_entry`)
   - Genera la imagen con Qwen (`qwen-image-3.0-pro` por defecto; se cambia con `QWEN_IMAGE_MODEL`)
   - Guarda la imagen en la carpeta `images` del mundo
3. Opciones disponibles:
   - **Estilo**: estilo artístico de la imagen (por defecto: "fantasy illustration")
   - **Relación de aspecto**: 1:1, 16:9, 9:16, 3:4 o 4:3

Si tu cliente genera imágenes por su cuenta, pídele el prompt con `generate_image_prompt_for_entry`, genera la imagen con el cliente y guárdala con `save_image_for_entry` (como ruta de fichero, URL o base64). Con Docker, una ruta tiene que estar dentro de la carpeta de mundos montada.

Para retocar una imagen ya generada, usa `edit_image` con una instrucción en inglés.

## Generación automática de esbozos

El MCP incluye una generación inteligente de esbozos que te ayuda a ampliar rápidamente tu mundo creando entradas provisionales para las entidades mencionadas en tu contenido.

### Cómo funciona

1. **Crea una entrada** con `create_world_entry`
2. **La respuesta incluye un análisis de esbozos** con las taxonomías y entradas existentes
3. **Claude identifica** las entidades que merecen su propia entrada (personajes, lugares, objetos, etc.)
4. **Crea los esbozos** con `create_stub_entries` y las entidades identificadas
5. **Las entradas esbozo** se crean con descripciones breves y se marcan como esbozos para desarrollarlas más adelante

### Características de las entradas esbozo

- **Descripciones breves**: 1 o 2 frases que explican qué es la entidad
- **Clasificación adecuada**: se colocan en la taxonomía correspondiente (existente o nueva)
- **Marcas de esbozo**: quedan claramente marcadas como pendientes de desarrollo
- **Sin duplicados**: no se crean entradas que ya existan
- **Creación de taxonomías**: pueden crear taxonomías nuevas si hace falta para nuevos tipos de entidad

Esta función te ayuda a mantener una cobertura completa del mundo sin perder de vista los elementos importantes mencionados en tus entradas detalladas.

## Generación de webs estáticas

El MCP puede generar webs estáticas atractivas a partir de tu contenido con Astro. Crea una web navegable que muestra tu mundo con:

- **Página de inicio** con la visión general del mundo y la navegación
- **Páginas de taxonomía** con la lista de entradas de cada categoría
- **Páginas de entrada** con el contenido completo y las imágenes
- **Diseño adaptable** que funciona en cualquier dispositivo
- **Rendimiento rápido** con ficheros estáticos optimizados

### Usar la generación de webs estáticas

1. **Construye tu mundo** con las herramientas de worldbuilding habituales
2. **Genera imágenes** para el contenido visual (opcional, pero recomendable)
3. **Usa la herramienta `build_static_site`** con la ruta de la carpeta de tu mundo
4. **Abre tu web** sirviendo la carpeta `site/` generada:
   ```bash
   cd carpeta-de-tu-mundo/site
   python3 -m http.server 8080
   ```
   Después abre http://localhost:8080 en el navegador

## Flujo recomendado

1. **Empieza** con el prompt `start-worldbuilding`
2. **Crea** el documento fundacional de tu mundo con los conceptos centrales
3. **Instancia** el proyecto con la herramienta `instantiate_world` y tu contenido fundacional
4. **Añade taxonomías** con `create_taxonomy`: primero sin directrices para obtener el prompt y después con las directrices generadas
5. **Desarrolla** entradas concretas con `create_world_entry`, que usa automáticamente el contexto de la taxonomía
6. **Crea entradas esbozo** para las entidades mencionadas con `create_stub_entries`
7. **Genera** imágenes de los elementos de tu mundo para darles vida visualmente
8. **Revisa** con regularidad la coherencia con el prompt `consistency-review`
9. **Continúa** cada sesión nueva con `continue-worldbuilding`

## Sesión de ejemplo

```
Usuario: Vamos a crear un mundo nuevo.

[El usuario elige el prompt "start-worldbuilding" en el menú del MCP]

Claude: [Muestra el prompt de worldbuilding]

Usuario: Quiero crear un mundo donde el sonido tenga propiedades mágicas.

Claude: [Ayuda a desarrollar el concepto y explora sus implicaciones]

Usuario: Creemos la estructura del proyecto.

Claude: [Usa la herramienta instantiate_world con el contenido del mundo y las taxonomías iniciales]

Usuario: Quiero añadir una taxonomía de "religiones" para desarrollar los sistemas de creencias.

Claude: [Usa la herramienta create_taxonomy con el nombre de la taxonomía y una descripción de cómo funcionan las religiones en este mundo]

Usuario: Creemos una entrada para la "Iglesia de la Resonancia".

Claude: [Usa la herramienta create_world_entry, que incluye automáticamente el contexto de la taxonomía de religiones]

Usuario: Veo que esta entrada menciona varios personajes y un artefacto sagrado. Creemos esbozos para ellos.

Claude: [Analiza el contenido y usa create_stub_entries para generar las entradas provisionales]

Usuario: Ahora genera una imagen para la visión general del mundo.

[El usuario usa la herramienta generate_image_from_markdown_file]

Claude: [Genera una imagen y la guarda en la carpeta images]
```

## Organización de ficheros

El MCP crea automáticamente carpetas de proyecto organizadas:

### Estructura del proyecto
Cada mundo tiene su propia carpeta única, con el nombre: `{nombre-del-mundo}-{sufijo-único}`

**Opciones de sufijo único**:
- `timestamp` (por defecto): `mi-mundo-20250603-143022`
- `uuid`: `mi-mundo-a1b2c3d4-e5f6-7890-abcd-ef1234567890`
- `short-uuid`: `mi-mundo-a1b2c3d4`

### Estructura de carpetas
- **overview/**: documentos centrales y fundación del mundo
- **taxonomies/**: ficheros de visión general de las taxonomías (sin subcarpetas)
- **entries/**: entradas detalladas organizadas por taxonomía
- **images/**: almacén centralizado de imágenes organizado por categoría
- **notes/**: notas de desarrollo y contenido en curso

### Organización de ficheros
- `overview/world-overview.md`: concepto central del mundo
- `taxonomies/{categoría}-overview.md`: descripciones de las taxonomías (estructura plana)
- `entries/{categoría}/{nombre-de-la-entrada}.md`: elementos detallados del mundo
- `images/{categoría}/{nombre-de-la-imagen}.png`: contenido visual organizado

## Requisitos

- Opcional: **clave de Qwen** en la variable de entorno `DASHSCOPE_API_KEY`, para que el servidor genere imágenes
- **Librería de Python Requests** (`requests`)
- **CLI de MCP**

## Consejos para que salga bien

- **Construye poco a poco**: empieza por los conceptos centrales antes de entrar en detalles
- **Crea grupos** de contenido relacionado que se apoyen unos en otros
- **Revisa con regularidad** la coherencia lógica
- **Calidad antes que cantidad**: mejor pocos elementos bien desarrollados
- **Sigue tus intereses**: deja que tu mundo surja de forma orgánica
- **Usa imágenes** para inspirar más worldbuilding y dar vida a los conceptos

## Solución de problemas

### Problemas con la generación de imágenes

- **Sin clave de API**: define la variable de entorno `DASHSCOPE_API_KEY`; con Docker, pásala también con `-e DASHSCOPE_API_KEY`
- **HTTP 401 o 403**: la clave no es válida para ese endpoint. Las claves de una región no sirven en otra; usa `QWEN_BASE_URL` si tu cuenta no es de Singapur
- **Errores de cuota**: revisa los créditos de tu Token Plan o la facturación de tu cuenta
- **Errores de importación**: instala `requests` con `pip install requests`

### Problemas con ficheros

- **Errores de permisos**: asegúrate de tener permisos de escritura en tu carpeta de trabajo
- **Problemas de rutas**: usa rutas absolutas o asegúrate de que la carpeta de trabajo es la correcta

## Tests

El sistema vibe-worldbuilding incluye una batería de tests completa para asegurar que todos los componentes funcionan bien juntos.

### Estructura de los tests

El sistema de tests usa mundos de prueba aislados para validar todo el proceso de worldbuilding:

```
tests/                # Código de los tests
├── run_tests.py      # Lanzador unificado de tests
├── test_e2e_simple.py       # Test de integración sencillo
└── test_e2e_integration.py  # Test de integración completo

test-worlds/          # Entornos de prueba aislados (ignorados por git)
├── unit/             # Mundos para tests unitarios de funciones concretas
├── integration/      # Mundos para tests de integración de extremo a extremo
└── performance/      # Mundos para tests de rendimiento y carga
```

### Ejecutar los tests

**Lanzador unificado:**
```bash
# Ejecutar todos los tests
python tests/run_tests.py

# Ejecutar un tipo concreto de test
python tests/run_tests.py integration --verbose
python tests/run_tests.py unit --verbose
python tests/run_tests.py performance --verbose

# Conservar los mundos de prueba para inspeccionarlos
python tests/run_tests.py integration --no-cleanup --verbose
```

**Tests individuales:**
```bash
# Test sencillo (funcionalidad básica)
python tests/test_e2e_simple.py --verbose --cleanup

# Test completo (creación de un mundo entero)
python tests/test_e2e_comprehensive.py --verbose --skip-images

# Test de integración completo (todas las funciones)
python tests/test_e2e_integration.py --verbose --cleanup
```

**Opciones de los tests:**
- `--verbose`: muestra la salida detallada
- `--cleanup`: borra los mundos de prueba al terminar
- `--base-dir ./test-worlds`: indica la carpeta de pruebas (por defecto: la carpeta actual)

### Cobertura de los tests

Los tests validan:

1. **Creación de mundos**: instanciación del proyecto con la estructura de carpetas correcta
2. **Gestión de taxonomías**: creación de taxonomías con directrices personalizadas
3. **Creación de entradas**: creación de contenido con generación automática de esbozos
4. **Generación de imágenes**: creación de contenido visual (requiere clave de Qwen)
5. **Construcción de la web**: generación de la web estática con galería
6. **Validación del contenido**: verificación de la estructura y los enlaces del contenido generado
7. **Organización de ficheros**: ubicación y nombres de fichero correctos
8. **Gestión de errores**: escenarios de fallo y recuperación

### Entornos de prueba

Los tests se ejecutan en carpetas aisladas `test-worlds/` que:
- No interfieren con proyectos de worldbuilding reales
- Se pueden crear y destruir sin riesgo
- Usan nombres deterministas para ser coherentes
- Permiten ejecutar tests en paralelo

### Datos de prueba

Los mundos de prueba usan contenido de fantasía predefinido para asegurar:
- Resultados coherentes entre ejecuciones
- Una cobertura completa de las funciones
- Patrones de uso realistas
- La validación de casos límite

### Tests de rendimiento

Los tests de integración incluyen mediciones de tiempo para detectar:
- Regresiones de rendimiento
- Patrones de uso de recursos
- Cuellos de botella en el proceso
- Problemas de límites de peticiones de la API

### Añadir tests nuevos

Al añadir funciones nuevas:
1. Añade tests unitarios para los componentes individuales
2. Actualiza los tests de integración para validar de extremo a extremo
3. Incluye tests de casos de error
4. Documenta qué datos de prueba hacen falta
5. Actualiza las métricas de cobertura

### Configuración de los tests

Los tests tienen en cuenta estas variables de entorno:
- `DASHSCOPE_API_KEY`: para probar la generación de imágenes con Qwen (`tests/test_images.py` simula la API y no la necesita)
- `TEST_TIMEOUT`: duración máxima de los tests (por defecto: 300 s)
- `TEST_CLEANUP`: limpieza automática de los mundos de prueba (por defecto: true)

## Licencia

Licencia MIT. Consulta el fichero LICENSE para más detalles.

## Cómo contribuir

¡Las contribuciones son bienvenidas! No dudes en abrir incidencias y propuestas de mejora.

### Flujo de desarrollo

1. **Haz un fork y clona** el repositorio
2. **Crea mundos de prueba** en `test-worlds/` para desarrollar
3. **Ejecuta los tests** para asegurarte de que la funcionalidad existente sigue funcionando
4. **Añade tests** para las funciones nuevas o las correcciones de errores
