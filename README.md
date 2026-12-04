# Vibe Worldbuilding MCP

> **Crea mundos de ficción detallados con Claude**, con taxonomías automáticas, entradas interconectadas, imágenes generadas con IA y webs navegables.

![Mundo de ejemplo](example-worlds/verdant-realms-20250604-143521/images/world-overview-header.png)

## ⚡ Inicio rápido

### 1. Instalar dependencias
```bash
# Dependencias de Python
pip install -e .

# Dependencias de Node.js
npm install
```

### 2. Configurar la API de FAL (opcional, para generar imágenes)
```bash
# Añade tu clave de la API de FAL a .env
echo "FAL_KEY=tu_clave_de_api" > .env
```

### 3. Configurar el servidor MCP
Añade esto a la configuración de Claude Desktop:
```json
{
  "mcpServers": {
    "vibe-worldbuilding": {
      "command": "python3",
      "args": ["./vibe_worldbuilding_server.py"],
      "env": {
        "FAL_KEY": "tu_clave_de_fal"
      }
    }
  }
}
```

### 4. Crear tu primer mundo
```
1. Pídele a Claude: "Crea un mundo de fantasía sobre islas flotantes"
2. Claude usa las herramientas MCP para construir la estructura completa del mundo
3. El mundo generado incluye entradas, imágenes y una web navegable
```

## 🌟 Qué obtienes

**Flujo completo de worldbuilding:**
- ✅ **Conceptos de mundo ricos**, con historia y atmósfera detalladas
- ✅ **Taxonomías personalizadas** (personajes, lugares, artefactos, etc.)
- ✅ **Entradas interconectadas** con referencias cruzadas automáticas
- ✅ **Imágenes generadas con IA** para los elementos visuales del mundo
- ✅ **Webs estáticas** con navegación y galerías de imágenes
- ✅ **Generación automática de esbozos** para las entidades mencionadas

## 📚 Documentación

| Documento | Para qué sirve |
|-----------|----------------|
| **[📖 Guía de uso](docs/README.md)** | Documentación de uso completa y ejemplos |
| **[⚡ Guía del flujo de trabajo](docs/WORKFLOW.md)** | Secuencia de comandos MCP y buenas prácticas |
| **[🔧 Guía de desarrollo](docs/DEVELOPMENT.md)** | Cómo contribuir y preparar el entorno de desarrollo |
| **[🏗️ Guía de arquitectura](docs/ARCHITECTURE.md)** | Diseño del sistema y detalles técnicos |

## 🧪 Tests

```bash
# Ejecutar todos los tests
python tests/run_tests.py

# Probar con generación de imágenes
python tests/test_e2e_comprehensive.py --verbose

# Conservar el mundo de prueba para explorarlo
python tests/test_e2e_comprehensive.py --verbose
```

## 🚀 Mundos de ejemplo

- **[Verdant Realms](example-worlds/)**: ecosistema de bosque bioluminiscente
- **[Mundos de prueba](test-worlds/)**: generados por los tests

## 📄 Licencia

Licencia MIT. Consulta [LICENSE](LICENSE) para más detalles.

---

**Hecho con Claude** 🤖 | **Funciona con MCP** ⚡ | **Mejorado con imágenes de IA** 🎨
