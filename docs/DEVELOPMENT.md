# Pautas de desarrollo con Claude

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

### Idioma
- Todo el texto que genera el servidor (prompts, plantillas, mensajes y la web) está en español
- Las secciones que se leen de los ficheros generados (`## Descripción`, `Visión general`) se definen en `config.py` (`DESCRIPTION_SECTION`, `OVERVIEW_SECTION`)
- El estilo visual y los prompts de imagen se piden en inglés, porque se envían tal cual al generador de imágenes
- Los nombres de herramientas, parámetros y ficheros se mantienen en inglés para no romper clientes existentes

## Flujo de desarrollo

### Añadir funciones nuevas
1. **Diseño**: planifica la función con el principio de LLM primero
2. **Esquema**: define tipos e interfaces en el módulo `types/`
3. **Implementación**: constrúyela en módulos centrados y de propósito único
4. **Integración**: conéctala al servidor principal con el mínimo acoplamiento
5. **Pruebas**: verifica que funciona de extremo a extremo

### Pruebas y validación
Al probar funciones de worldbuilding o hacer cambios que afecten a la web estática:
1. **Reconstruye siempre la web** después de los cambios con `build_static_site`
2. **Verifica que la web se sirve bien**: comprueba que los cambios aparecen en el HTML generado
3. **Comprueba que los enlaces cruzados funcionan**: los enlaces Markdown deben convertirse en anclas HTML que funcionen
4. **Prueba la navegación**: confirma que taxonomías y entradas están bien enlazadas en la estructura de la web

Así te aseguras de que todo funciona de extremo a extremo en la experiencia real del usuario, no solo en las herramientas de desarrollo.

### Pautas de pruebas
**NUNCA edites directamente los mundos de ejemplo**:
- Los mundos de ejemplo son implementaciones de referencia que deben permanecer estables
- Úsalos solo para pruebas y verificaciones de lectura
- Para probar modificaciones, crea mundos de prueba temporales o usa datos de prueba dedicados
- Si hace falta actualizar un mundo de ejemplo, modifica el código de generación, no los ficheros

### Pautas de diseño de herramientas
**Mejor ampliar las herramientas existentes que crear otras nuevas**:
- Antes de crear una herramienta, piensa si la funcionalidad cabe en una existente
- Usa parámetros opcionales y bifurcaciones dentro de la herramienta para cubrir varios casos de uso
- Mantén mínima la superficie de herramientas para reducir la complejidad para los usuarios
- Crea herramientas nuevas solo cuando la funcionalidad sea realmente distinta y no pueda integrarse razonablemente
- En caso de duda, amplía una herramienta existente en lugar de crear una nueva
