# Flujo completo de worldbuilding

Este documento describe el proceso completo, de principio a fin, para crear un mundo entero con el sistema Vibe Worldbuilding MCP.

## Visión general

El flujo completo lleva un mundo desde el concepto inicial hasta un mundo desarrollado, coherente y publicado, con:
- Una visión general y una fundación del mundo ricas
- Varias taxonomías con directrices personalizadas
- Más de 20-30 entradas detalladas repartidas entre todas las taxonomías
- Entradas esbozo generadas automáticamente para las entidades mencionadas
- Análisis de coherencia y mejoras
- Imágenes generadas de los conceptos clave
- Una web estática para explorarlo

## Fase 1: Fundación del mundo

### 1.1 Crear la estructura del mundo
Usa `instantiate_world` con:
- Un nombre de mundo atractivo
- Una visión general rica, de 3 o 4 párrafos
- 4-6 taxonomías iniciales que recojan los elementos centrales del mundo

**Ejemplo de llamada:**
```
mcp__vibe-worldbuilding__instantiate_world
Parámetros:
- world_name: "El Archipiélago Carmesí"
- world_content: "Un vasto mundo oceánico de islas flotantes unidas por puentes de coral carmesí..."
- taxonomies: [
    {"name": "Islas del Cielo", "description": "Las principales masas de tierra flotantes y sus rasgos únicos"},
    {"name": "Arquitectos del Coral", "description": "Los misteriosos seres que dan forma a los puentes vivos"},
    {"name": "Naves de Viento", "description": "Embarcaciones que surcan las corrientes aéreas entre las islas"}
  ]
- base_directory: "./example_worlds"
```

Esto, automáticamente:
- Crea la estructura de carpetas del mundo, con la carpeta de metadatos
- Genera una solicitud de estilo visual a partir de los temas del mundo
- Crea las imágenes de la visión general y el favicon
- Prepara las carpetas de las taxonomías

**Ejemplos de taxonomías para mundos de fantasía:**
- Personajes / Héroes / Habitantes
- Lugares / Reinos / Parajes
- Sistemas de magia / Poderes / Habilidades
- Artefactos / Objetos / Reliquias
- Organizaciones / Facciones / Grupos
- Criaturas / Monstruos / Seres

### 1.2 Generar el estilo visual
Después de crear el mundo:
1. Revisa la solicitud de estilo visual generada en `metadata/visual_style_request.md`
2. Genera una descripción de estilo visual de 2 o 3 frases que capture la estética del mundo. Escríbela en inglés, porque se envía tal cual al generador de imágenes
3. Guárdala en `metadata/visual_style.txt` con la herramienta Write de Claude Code

**Ejemplos de estilos visuales:**
- "Epic fantasy oil painting style with rich earth tones and golden accents. Dramatic chiaroscuro lighting with deep shadows and warm highlights."
- "Cyberpunk digital art with neon purple and electric blue accents against dark urban backgrounds. Moody atmospheric lighting with volumetric fog effects."
- "Clean vector art style with a limited palette of blues and whites. Soft, diffused lighting and minimalist composition."

### 1.3 Desarrollar las taxonomías
Para cada taxonomía, usa el enfoque simplificado de LLM primero:

**Recomendado:** usa `create_taxonomy_with_llm_guidelines` para obtener los mejores resultados:
1. Llámala con el nombre y la descripción de la taxonomía (sin directrices)
2. Responde al prompt generado con directrices flexibles y atractivas
3. Vuelve a llamarla con las directrices que ha generado el LLM para crear la taxonomía

**Ejemplo de llamadas:**
```
# Primera llamada: obtener el prompt
mcp__vibe-worldbuilding__create_taxonomy_with_llm_guidelines
Parámetros:
- world_directory: "./example_worlds/el-archipiélago-carmesí-20250614-123456"
- taxonomy_name: "Islas del Cielo"
- taxonomy_description: "Las principales masas de tierra flotantes y sus rasgos únicos"

# Segunda llamada: después de generar las directrices
mcp__vibe-worldbuilding__create_taxonomy_with_llm_guidelines
Parámetros:
- world_directory: "./example_worlds/el-archipiélago-carmesí-20250614-123456"
- taxonomy_name: "Islas del Cielo"
- taxonomy_description: "Las principales masas de tierra flotantes y sus rasgos únicos"
- llm_generated_guidelines: "[Tus directrices generadas...]"
```

**Alternativa:** usa `create_taxonomy` (proceso antiguo en dos pasos):
1. Llámala sin directrices para obtener la estructura generada por el LLM
2. Vuelve a llamarla con las directrices generadas para crear la carpeta de la taxonomía

La herramienta simplificada evita errores en el flujo y garantiza un uso coherente del sistema mejorado de directrices flexibles.

## Fase 2: Creación de contenido

### 2.1 Crear las entradas principales
Crea 4-6 entradas por taxonomía, centrándote en:
- **Personajes y lugares centrales** que impulsan los conflictos del mundo
- **Elementos interconectados** que se mencionan entre sí
- **Distintos niveles de detalle**: unas entradas detalladas y otras breves

**Ejemplo de llamadas:**
```
# Primera llamada: obtener el contexto del mundo
mcp__vibe-worldbuilding__create_world_entry
Parámetros:
- world_directory: "./example_worlds/el-archipiélago-carmesí-20250614-123456"
- taxonomy: "Islas del Cielo"
- entry_name: "La Aguja Celestial"

# Segunda llamada: crear la entrada con su contenido
mcp__vibe-worldbuilding__create_world_entry
Parámetros:
- world_directory: "./example_worlds/el-archipiélago-carmesí-20250614-123456"
- taxonomy: "Islas del Cielo"
- entry_name: "La Aguja Celestial"
- entry_content: "# La Aguja Celestial\n\nLa isla flotante más alta del archipiélago..."
```

### 2.2 Generación automática de esbozos
El sistema, automáticamente:
- Identifica entidades mencionadas en las entradas que todavía no existen
- Crea entradas esbozo con descripciones de 1 o 2 frases
- Las coloca en las taxonomías adecuadas

### 2.3 Ampliar el contenido
Apunta a más de 20-30 entradas en total:
- Convirtiendo los esbozos clave en entradas completas
- Añadiendo entradas nuevas que conecten con las existentes
- Asegurando una buena cobertura de todas las taxonomías

## Fase 3: Procesamiento del contenido

### 3.1 Generar descripciones
Usa `generate_entry_descriptions` para:
- Analizar todas las entradas y generar descripciones coherentes
- Crear resúmenes concisos para la navegación y la búsqueda

### 3.2 Aplicar las descripciones
Usa `add_entry_frontmatter` para:
- Añadir las descripciones generadas al frontmatter de las entradas
- Asegurar metadatos coherentes en todas las entradas

## Fase 4: Análisis de coherencia

### 4.1 Ejecutar el análisis
Usa `analyze_world_consistency` para:
- Tomar una muestra aleatoria de 15-20 entradas
- Identificar incoherencias, contradicciones y conexiones que faltan
- Generar propuestas de edición concretas

### 4.2 Aplicar las correcciones
Revisa el análisis y:
- Corrige las incoherencias en los nombres
- Resuelve los conflictos de cronología
- Añade las referencias cruzadas que faltan
- Refuerza las conexiones del mundo

### 4.3 Mejora iterativa
- Ejecuta el análisis de coherencia varias veces
- Cada pasada debería encontrar menos problemas
- Sigue hasta que no queden incoherencias importantes

## Fase 5: Mejora visual

### 5.1 Generar prompts de imagen
Para las entradas clave, usa `generate_image_prompt_for_entry`:
1. Llámala sin `image_prompt` para obtener las indicaciones para un prompt óptimo
2. Genera un prompt de imagen de 30-40 palabras, en inglés, con detalles visuales
3. Vuelve a llamarla con el prompt generado para guardarlo en el frontmatter de la entrada

### 5.2 Generar imágenes
Usa `generate_image_from_markdown_file` con las entradas que tengan prompt de imagen:
- **Coherencia de estilo automática**: usa automáticamente el estilo visual del mundo
- **Orden de prioridad**: estilo del mundo > prompt de imagen > estilo por defecto
- **Almacenamiento organizado**: las imágenes se guardan en `images/[taxonomía]/[entrada].png`
- **Necesita clave de Qwen** (`DASHSCOPE_API_KEY`, del Token Plan o de pago por uso)

Si el servidor no tiene clave pero el cliente sabe generar imágenes, genera la imagen con el cliente a partir del prompt de la entrada y guárdala con `save_image_for_entry` (ruta de fichero, URL o base64). Para la visión general, usa `image_name` con `world-overview-header`, `world-overview-atmosphere`, `world-overview-concept` o `favicon`.

### 5.3 Retocar imágenes
Usa `edit_image` con la imagen (o el fichero de la entrada) y una instrucción en inglés. Por defecto guarda una copia (`[entrada]-v2.png`); con `replace: true` sustituye el original.

**Entradas a las que conviene poner imagen:**
- La visión general del mundo (se crea automáticamente al instanciarlo)
- Lugares y distritos clave
- Personajes y líderes importantes
- Criaturas y seres únicos
- Artefactos y objetos significativos

### 5.3 Integración de imágenes
- Las imágenes se integran automáticamente en la estructura del mundo
- Tanto el Markdown original como la web estática incluyen las imágenes
- Estilo visual coherente en todas las imágenes del mundo
- Las páginas de galería muestran todo el arte generado

## Fase 6: Publicación

### 6.1 Construir la web estática
Usa `build_static_site` para:
- Generar la web completa con navegación
- Crear las páginas de visión general de cada taxonomía
- Construir las páginas de cada entrada
- Incluir las galerías de imágenes

### 6.2 Revisión final
- Prueba la navegación y los enlaces de la web
- Verifica que todo el contenido se muestra bien
- Comprueba la integración de las imágenes
- Valida la organización de las taxonomías

## Controles de calidad

### Calidad del contenido
- [ ] La visión general del mundo es atractiva y fija los conceptos centrales
- [ ] El estilo visual está guardado en metadata/visual_style.txt
- [ ] Cada taxonomía tiene 4 o más entradas
- [ ] Las entradas se mencionan entre sí de forma natural
- [ ] Número total de entradas: más de 20-30
- [ ] Hay una mezcla de entradas detalladas y breves

### Calidad de la coherencia
- [ ] No hay contradicciones en los nombres
- [ ] La cronología es coherente
- [ ] Las referencias cruzadas son lógicas
- [ ] El tono y el estilo son coherentes
- [ ] Se respetan las reglas del mundo

### Calidad técnica
- [ ] Todas las entradas tienen un frontmatter correcto
- [ ] El estilo visual es coherente en todas las imágenes
- [ ] Los prompts de imagen están guardados en el frontmatter cuando corresponde
- [ ] Las imágenes se generan bien con el estilo del mundo
- [ ] La web estática se construye sin errores
- [ ] La navegación funciona correctamente
- [ ] Todos los enlaces funcionan

## Resultados de una prueba real

Probamos este flujo completo con "The Shattered Realms" y obtuvimos:

### Contenido creado
- **29 entradas en total** repartidas en 6 taxonomías
- **13 entradas completas y detalladas**, muy interconectadas
- **16 entradas esbozo** para entidades mencionadas
- **Generación automática de imágenes** de los conceptos clave
- **Web estática completa** con navegación

### Hallazgos del análisis de coherencia
El análisis de 20 entradas aleatorias identificó:
- Referencias cruzadas que faltaban entre entradas relacionadas
- Oportunidades para ampliar esbozos clave
- Relaciones cronológicas que podían quedar más claras
- Conexiones entre organizaciones que había que reforzar

### Factores clave del éxito
1. **Una fundación del mundo rica**, con un conflicto central claro (el caos mágico)
2. **Taxonomías interconectadas** que se mencionan entre sí de forma natural
3. **Generación automática de esbozos**, que crea patrones de crecimiento orgánico
4. **Varias pasadas de coherencia** que encuentran y corrigen problemas
5. **Ampliación progresiva** de esbozos a entradas completas

## Tiempo estimado

- **Fase 1**: 10-15 minutos (fundación)
- **Fase 2**: 30-45 minutos (creación de contenido)
- **Fase 3**: 5-10 minutos (procesamiento)
- **Fase 4**: 15-20 minutos (coherencia)
- **Fase 5**: 10-15 minutos (imágenes)
- **Fase 6**: 5-10 minutos (publicación)

**Total**: 75-115 minutos para un mundo completo

## Consejos para que salga bien

1. **Empieza por el conflicto**: la visión general debe fijar las tensiones centrales
2. **Piensa en conexiones**: cada entrada debería mencionar 2 o 3 elementos más
3. **Acepta las incoherencias**: deja que la herramienta de coherencia las encuentre y las corrija
4. **Itera a menudo**: ejecuta el análisis de coherencia varias veces
5. **Mezcla niveles de detalle**: no todas las entradas tienen que ser una novela
6. **Confía en la automatización**: deja que la generación de esbozos guíe el crecimiento orgánico

## Errores habituales

- Crear entradas aisladas que no conectan con nada
- Detallarlo todo demasiado (exceso de contenido)
- Saltarse las fases de análisis de coherencia
- No iterar con lo que dice el análisis
- No fijar pronto unas reglas del mundo claras

Este flujo garantiza que acabes con un mundo rico, coherente y explorable, que se sienta vivido e interconectado.
