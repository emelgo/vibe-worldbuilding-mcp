# Vibe Worldbuilding MCP

> **Crea mundos de ficción detallados con tu asistente de IA** (Claude, Gemini CLI, Codex, Copilot o cualquier cliente MCP), con taxonomías automáticas, entradas interconectadas, imágenes generadas con IA y webs navegables.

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
        "-e", "DASHSCOPE_API_KEY",
        "ghcr.io/emelgo/vibe-worldbuilding-mcp:latest"
      ],
      "env": {
        "DASHSCOPE_API_KEY": "sk-sp-tu_clave_del_token_plan (opcional, para imágenes)"
      }
    }
  }
}
```

Reinicia Claude Desktop. Docker Desktop tiene que estar abierto.

### 4. Conectarlo a Claude Code

Desde la carpeta donde quieras guardar los mundos, en PowerShell:

```powershell
claude mcp add vibe-worldbuilding -e DASHSCOPE_API_KEY=sk-sp-tu_clave -- docker run -i --rm -v "${PWD}:/worlds" -e DASHSCOPE_API_KEY ghcr.io/emelgo/vibe-worldbuilding-mcp:latest
```

Si no quieres que el servidor genere imágenes, quita las dos menciones a `DASHSCOPE_API_KEY`.

En macOS o Linux cambia `${PWD}` por `$(pwd)`. En Linux, añade `--user "$(id -u):$(id -g)"` para que los ficheros creados sean tuyos y no de root.

### 5. Otros clientes MCP

El servidor es un MCP estándar por stdio, así que funciona con cualquier cliente que admita MCP. Solo hay que decirle que ejecute el mismo comando `docker run`. La clave de Qwen se pone en el `env` del cliente y se pasa al contenedor con `-e`.

**Gemini CLI** (`~/.gemini/settings.json`, o `.gemini/settings.json` en la carpeta del proyecto):

```json
{
  "mcpServers": {
    "vibe-worldbuilding": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-v", "C:\\Users\\TU_USUARIO\\Documents\\Mundos:/worlds", "-e", "DASHSCOPE_API_KEY", "ghcr.io/emelgo/vibe-worldbuilding-mcp:latest"],
      "env": { "DASHSCOPE_API_KEY": "sk-sp-tu_clave_del_token_plan" }
    }
  }
}
```

**Codex** (`~/.codex/config.toml`):

```toml
[mcp_servers.vibe-worldbuilding]
command = "docker"
args = ["run", "-i", "--rm", "-v", "C:\\Users\\TU_USUARIO\\Documents\\Mundos:/worlds", "-e", "DASHSCOPE_API_KEY", "ghcr.io/emelgo/vibe-worldbuilding-mcp:latest"]
env = { DASHSCOPE_API_KEY = "sk-sp-tu_clave_del_token_plan" }
```

Otros clientes, como VS Code con Copilot o Cursor, usan el mismo esquema de `command`, `args` y `env`. Consulta su documentación para saber dónde va el fichero.

### 6. Crear tu primer mundo
```
1. Pídele a tu asistente: "Crea un mundo de fantasía sobre islas flotantes"
2. El asistente usa las herramientas MCP para construir la estructura completa del mundo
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
        "DASHSCOPE_API_KEY": "sk-sp-tu_clave_del_token_plan"
      }
    }
  }
}
```

Puedes saber la ruta del comando con `where vibe-worldbuilding` en PowerShell. Para Claude Code:

```powershell
claude mcp add vibe-worldbuilding -e VIBE_WORLDBUILDING_DIR="$env:USERPROFILE\Documents\Mundos" -- vibe-worldbuilding
```

`VIBE_WORLDBUILDING_DIR` es la carpeta donde se crean los mundos. Conviene fijarla con Claude Desktop, porque su carpeta de trabajo no es la tuya (en Windows suele ser la de instalación de la aplicación). Si no la defines, se usa la carpeta actual. La clave de Qwen también puede ir en un fichero `.env` en la raíz del repositorio (`DASHSCOPE_API_KEY=tu_clave`).

## 🖼️ Imágenes

El servidor no depende de ningún proveedor concreto para las imágenes. Hay dos formas de conseguirlas:

**1. Que las genere el servidor con Qwen.** Define `DASHSCOPE_API_KEY` con tu clave de Alibaba Cloud Model Studio:

- Con el **Token Plan** (claves que empiezan por `sk-sp-`) se usa su endpoint de Singapur, `https://token-plan.ap-southeast-1.maas.aliyuncs.com/api/v1`.
- Con una clave de **pago por uso** se usa `https://dashscope-intl.aliyuncs.com/api/v1`, también de Singapur.

Variables opcionales:

| Variable | Para qué sirve | Por defecto |
|---|---|---|
| `QWEN_IMAGE_MODEL` | Modelo de imagen | `qwen-image-3.0-pro` |
| `QWEN_BASE_URL` | Otro endpoint o región (termina en `/api/v1`). Las claves de una región no sirven en otra | según la clave |

Con Docker, cada variable tiene que ir en `env` **y** en un `-e NOMBRE` de `args`. Docker solo pasa al contenedor las variables que se le piden con `-e`. Por ejemplo, para cambiar el modelo añade `"-e", "QWEN_IMAGE_MODEL"` a `args` y `"QWEN_IMAGE_MODEL": "..."` a `env`.

Con la clave definida, el servidor genera imágenes al crear el mundo (cabecera, atmósfera, concepto y favicon) y al crear entradas que tengan `image_prompt`. También puedes pedirlas con `generate_image_from_markdown_file`. La herramienta `edit_image` crea una versión nueva de una imagen siguiendo una instrucción (por ejemplo, «make it night time»). Por defecto la guarda como copia (`nombre-v2.png`) y solo sustituye el original si se lo pides.

**2. Que las genere el cliente.** Si el programa que usa el MCP sabe generar imágenes por su cuenta, el servidor le da el prompt con `generate_image_prompt_for_entry` y guarda el resultado con `save_image_for_entry`. La imagen se le puede pasar como ruta de fichero, URL o base64. Con Docker, una ruta tiene que estar dentro de la carpeta de mundos montada (`/worlds/...`).

Las apps de chat con suscripción, como Gemini o ChatGPT, no pueden pasar a un MCP las imágenes que generan. Esta vía sirve con clientes que dejan la imagen en un fichero o una URL, por ejemplo Gemini CLI con una extensión de imágenes. Ojo: esas extensiones suelen pedir su propia clave de API.

Los prompts de imagen se escriben en inglés, porque se envían tal cual al generador.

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
