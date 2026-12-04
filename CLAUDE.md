# Pautas de desarrollo con Claude

## Ubicación de este fichero para Claude Code

Claude Code espera este CLAUDE.md en la raíz del proyecto para descubrirlo automáticamente:
- Claude lee los ficheros CLAUDE.md de forma recursiva desde la carpeta de trabajo actual hasta la raíz
- Las pautas específicas del proyecto deben estar en el CLAUDE.md de la raíz y subirse al control de versiones
- Así se mantienen prácticas de desarrollo coherentes entre miembros del equipo y sesiones
- El fichero se carga automáticamente cuando Claude Code se ejecuta en la carpeta de este proyecto

## Alcance del proyecto
**Este proyecto construye el servidor MCP de worldbuilding y sus herramientas, NO mundos concretos**:
- Desarrollamos el servidor MCP que hace posible el worldbuilding
- Creamos herramientas que generan, gestionan y procesan el contenido de los mundos
- NO creamos scripts puntuales para arreglar mundos concretos
- Todas las correcciones se implementan en las propias herramientas MCP
- Los mundos de ejemplo son implementaciones de referencia, no el entregable principal

## Principios de diseño

### Delegar la inteligencia en el LLM cliente
Cuando una función requiera analizar contenido, detectar entidades o entender semántica, **crea siempre herramientas o funciones que permitan al LLM cliente hacer el análisis** en lugar de implementar la lógica en código.

**Ejemplo**: para la generación automática de esbozos, en lugar de escribir código que analice el contenido y detecte referencias a entidades, crea una herramienta que presente el contenido al LLM cliente y le pida que identifique qué debería convertirse en una entrada esbozo.

**Ventajas**:
- Aprovecha la mejor comprensión del lenguaje natural del LLM
- Es más flexible y sensible al contexto que los enfoques basados en reglas
- Es más fácil de mantener y de adaptar a distintos tipos de contenido
- Gestiona mejor los casos límite y las referencias con matices

## Principios de arquitectura

### Tamaño de ficheros y modularidad
**Mantén los módulos centrados y manejables para Claude Code:**
- **200-500 líneas por fichero**: lo óptimo para que Claude entienda todo el contexto rápido
- **Responsabilidad única**: cada módulo se ocupa de un aspecto claro de la funcionalidad
- **Interfaces claras**: funciones bien definidas, con anotaciones de tipo y docstrings
- **Acoplamiento mínimo**: los módulos dependen de abstracciones, no de implementaciones

### Estructura del proyecto
```
vibe_worldbuilding/
├── server.py              # Configuración principal del servidor MCP (~100 líneas)
├── config.py              # Configuración y constantes (~50 líneas)
├── prompts/               # Organizados por categoría de prompt
├── tools/                 # Un fichero por grupo lógico de herramientas
├── utils/                 # Utilidades y funciones auxiliares compartidas
└── types/                 # Definiciones de tipos y esquemas
```

### Estrategia de refactorización
1. **Extrae primero los esquemas**: crea las definiciones de tipos antes de dividir la lógica
2. **Agrupa la funcionalidad relacionada**: las herramientas que trabajan juntas van juntas
3. **Conserva las interfaces**: mantén las firmas de las herramientas MCP durante la refactorización
4. **Prueba de forma incremental**: verifica que todo funciona después de cada fase
5. **Imports claros**: dependencias explícitas y mínimas

### Ventajas para Claude Code
- **Análisis más rápido**: los ficheros pequeños se cargan y se entienden antes
- **Mejor aislamiento de errores**: los problemas quedan acotados a módulos concretos
- **Navegación más fácil**: límites y responsabilidades de módulo claros
- **Contexto centrado**: Claude puede entender cada pieza por separado
- **Desarrollo incremental**: se añaden funciones sin tocar la lógica central

## Funciones actuales

### Generación automática de esbozos
- El LLM cliente identifica en el contenido generado las entidades que deberían convertirse en entradas esbozo
- El sistema crea entradas esbozo mínimas, de 1 o 2 frases, para las entidades nuevas
- Está integrada en el flujo de `create_world_entry`

### Arquitectura modular (fase 2 completada)
- **entries/creation.py**: creación de entradas con integración del contexto
- **entries/stub_generation.py**: análisis y creación automática de esbozos
- **entries/content_processing.py**: operaciones de descripciones por lotes
- **entries/utilities.py**: funciones auxiliares compartidas
- **tools/entries.py**: patrón de enrutador limpio para mantener la compatibilidad

### Idioma
- Todo el texto que genera el servidor (prompts, plantillas, mensajes y la web) está en español
- Las secciones que se leen de los ficheros generados (`## Descripción`, `Visión general`) se definen en `config.py` (`DESCRIPTION_SECTION`, `OVERVIEW_SECTION`); no las escribas a mano en otros sitios
- El estilo visual y los prompts de imagen se piden en inglés, porque se envían tal cual al generador de imágenes
- Los nombres de herramientas, parámetros y ficheros se mantienen en inglés para no romper clientes existentes

## Flujo de desarrollo

### Añadir funciones nuevas
1. **Diseño**: planifica la función con el principio de LLM primero
2. **Esquema**: define tipos e interfaces en el módulo `types/`
3. **Implementación**: constrúyela en módulos centrados y de propósito único
4. **Integración**: conéctala al servidor principal con el mínimo acoplamiento
5. **Pruebas**: verifica que funciona de extremo a extremo

### Depurar problemas habituales
**Cuando el código no se comporta como esperas, suele ser un problema de flujo lógico, NO de caché:**
- **Varias funciones**: comprueba si hay varias funciones parecidas a las que se está llamando
- **Enrutado de herramientas**: verifica que el servidor MCP invoca el manejador correcto
- **Flujo de parámetros**: sigue cómo pasan los argumentos por la pila de llamadas
- **Precedencia de funciones**: busca conflictos de nombres o problemas de imports
- **No supongas que es la caché**: los problemas de importación de módulos son raros; céntrate primero en la lógica

### Estándares de calidad del código
- **Ejecuta SIEMPRE los tests antes de hacer commit**: usa `python tests/test_e2e_simple.py` o los tests completos
- Ejecuta `python scripts/lint.py` antes de hacer commit
- Sigue la pauta de 200-500 líneas por módulo
- Mantén la compatibilidad de las firmas de las herramientas MCP
- Usa tests de integración completos en la carpeta `tests/`
- Documenta las decisiones de arquitectura en `docs/ARCHITECTURE.md`

## Infraestructura de tests
- **Tests E2E completos**: validan todo el proceso de worldbuilding
- **Tests de integración**: verifican los flujos de las herramientas MCP
- **Aislamiento de los tests**: limpieza automática de los mundos de prueba
- **Preparado para CI/CD**: batería de tests estructurada en la carpeta `tests/`

## Flujo de worldbuilding y construcción de la web
- **Consulta la documentación del flujo**: para instrucciones detalladas de worldbuilding y construcción de la web, mira `docs/COMPLETE_WORKFLOW.md`
- **Construir webs estáticas**: usa la herramienta MCP `mcp__vibe-worldbuilding__build_static_site` con los parámetros:
  - `world_directory`: ruta a la carpeta del mundo
  - `action`: "build" (para generar los ficheros estáticos)
- **Fases del flujo completo**: el documento del flujo describe todas las fases, desde la fundación del mundo hasta la publicación

## Recordatorios importantes
- Haz lo que se te pide; ni más ni menos
- NUNCA crees ficheros salvo que sean absolutamente necesarios para lograr el objetivo
- Prefiere SIEMPRE editar un fichero existente a crear uno nuevo
- NUNCA crees por iniciativa propia ficheros de documentación (*.md) o README salvo que se pidan expresamente
