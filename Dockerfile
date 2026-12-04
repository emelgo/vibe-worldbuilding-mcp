# Imagen del servidor MCP Vibe Worldbuilding con todo lo necesario:
# Python para el servidor y Node.js + Astro para construir la web del mundo.
#
#   docker build -t vibe-worldbuilding-mcp .
#   docker run -i --rm -v "<carpeta de mundos>:/worlds" vibe-worldbuilding-mcp
#
# El servidor habla MCP por stdio, así que hay que lanzarlo con -i.

FROM node:22-bookworm-slim AS node

FROM python:3.12-slim-bookworm

# Node.js y npm, copiados de la imagen oficial de Node
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && node --version && npm --version

ENV PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    ASTRO_TELEMETRY_DISABLED=1 \
    NPM_CONFIG_UPDATE_NOTIFIER=false \
    VIBE_WORLDBUILDING_DIR=/worlds

WORKDIR /app

# Dependencias primero, para aprovechar la caché de capas
COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund && npm cache clean --force

# Código del servidor y de la web
COPY vibe_worldbuilding ./vibe_worldbuilding
COPY vibe_worldbuilding_server.py astro.config.mjs tsconfig.json ./
COPY src ./src
COPY public ./public

# Aquí se montan los mundos del usuario
RUN mkdir -p /worlds
VOLUME ["/worlds"]

ENTRYPOINT ["python", "/app/vibe_worldbuilding_server.py"]
