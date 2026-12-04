# Vibe Worldbuilding MCP

> **Crea mundos de ficción detallados con Claude**, con taxonomías automáticas, entradas interconectadas, imágenes generadas con IA y webs navegables.

![Mundo de ejemplo](example-worlds/the-covenant-of-realms-20250623-201933/images/world-overview-header.png)

## ⚡ Inicio rápido con Docker (recomendado)

Con Docker no hace falta instalar Python ni Node.js: la imagen lleva el servidor MCP y todo lo necesario para construir la web del mundo. Solo necesitas [Docker Desktop](https://www.docker.com/products/docker-desktop/).

### 1. Conseguir la imagen

Si la imagen está publicada en GitHub Container Registry (la publica el workflow `.github/workflows/docker.yml` en cada cambio de `main`):

```powershell
docker pull ghcr.io/emelgo/vibe-worldbuilding-mcp:latest
```

O constrúyela tú desde la carpeta del repositorio:

```powershell
docker build -t ghcr.io/emelgo/vibe-worldbuilding-mcp:latest .
```

### 2. Elegir la carpeta de los mundos

Crea una carpeta en tu equipo para guardar los mundos, por ejemplo `C:\Users\TU_USUARIO\Documents\Mundos`. Se monta dentro del contenedor como `/worlds`, así que las herramientas verán rutas como `/worlds/mi-mundo-20250101-120000`: es la misma carpeta que tienes en Windows.

### 3. Conectarlo a Claude Desktop

Abre *Configuración > Desarrollador > Editar configuración* (el fichero es `%APPDATA%\Claude\claude_desktop_config.json`) y añade:

```json
{
  "mcpServers": {
    "vibe-worldbuilding": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "-v", "C:\\Users\\TU_USUARIO\\Documents\\Mundos:/worlds",
        "-e", "FAL_KEY",
        "ghcr.io/emelgo/vibe-worldbuilding-mcp:latest"
      ],
      "env": {
        "FAL_KEY": "tu_clave_de_fal (opcional, para imágenes)"
      }
    }
  }
}
```

Reinicia Claude Desktop. Docker Desktop tiene que estar abierto.

### 4. Conectarlo a Claude Code

Desde la carpeta donde quieras guardar los mundos, en PowerShell:

```powershell
claude mcp add vibe-worldbuilding -- docker run -i --rm -v "${PWD}:/worlds" -e FAL_KEY ghcr.io/emelgo/vibe-worldbuilding-mcp:latest
```

En macOS o Linux cambia `${PWD}` por `$(pwd)`. En Linux, añade `--user "$(id -u):$(id -g)"` para que los ficheros creados sean tuyos y no de root.

### 5. Crear tu primer mundo
```
1. Pídele a Claude: "Crea un mundo de fantasía sobre islas flotantes"
2. Claude usa las herramientas MCP para construir la estructura completa del mundo
3. El mundo generado incluye entradas, imágenes y una web navegable
```

La web se genera en la carpeta `site` de cada mundo. Para verla, abre un terminal en esa carpeta y ejecuta `python -m http.server 8000` (o cualquier servidor estático) y visita http://localhost:8000. Abrir `index.html` con doble clic no funciona bien porque los enlaces son absolutos.

## 🛠️ Instalación sin Docker

Necesitas Python 3.10 o superior y Node.js 20 o superior.

```powershell
# Desde la carpeta del repositorio
pip install -e .
npm install
```

Eso instala el comando `vibe-worldbuilding`. Configuración para Claude Desktop en Windows:

```json
{
  "mcpServers": {
    "vibe-worldbuilding": {
      "command": "C:\\ruta\\al\\python\\Scripts\\vibe-worldbuilding.exe",
      "env": {
        "VIBE_WORLDBUILDING_DIR": "C:\\Users\\TU_USUARIO\\Documents\\Mundos",
        "FAL_KEY": "tu_clave_de_fal"
      }
    }
  }
}
```

Puedes saber la ruta del comando con `where vibe-worldbuilding` en PowerShell. Para Claude Code:

```powershell
claude mcp add vibe-worldbuilding -e VIBE_WORLDBUILDING_DIR="$env:USERPROFILE\Documents\Mundos" -- vibe-worldbuilding
```

`VIBE_WORLDBUILDING_DIR` es la carpeta donde se crean los mundos. Conviene fijarla con Claude Desktop, porque su carpeta de trabajo no es la tuya (en Windows suele ser la de instalación de la aplicación). Si no la defines, se usa la carpeta actual. La clave de FAL también puede ir en un fichero `.env` en la raíz del repositorio (`FAL_KEY=tu_clave`).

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

- **[The Covenant of Realms](example-worlds/the-covenant-of-realms-20250623-201933/)**: reinos de fantasía unidos por el comercio contra la Nulidad
- **[The Eternal Decay](example-worlds/the-eternal-decay-20250622-135244/)**: un mundo de hongos y tiempo simultáneo
- **[Mundos de prueba](test-worlds/)**: generados por los tests

## 📄 Licencia

Licencia MIT. Consulta [LICENSE](LICENSE) para más detalles.

---

**Hecho con Claude** 🤖 | **Funciona con MCP** ⚡ | **Mejorado con imágenes de IA** 🎨
