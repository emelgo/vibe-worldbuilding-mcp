// @ts-check
import { createReadStream, existsSync, readFileSync, statSync } from 'node:fs';
import { extname, join, normalize, resolve, sep } from 'node:path';
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';

/** Carpeta del mundo activo: VIBE_WORLD_DIR o el fichero .vibe-world. */
function worldDir() {
  if (process.env.VIBE_WORLD_DIR) return resolve(process.env.VIBE_WORLD_DIR);
  const pointer = resolve('.vibe-world');
  return existsSync(pointer) ? resolve(readFileSync(pointer, 'utf-8').trim()) : undefined;
}

const MIME = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif' };

/**
 * En `npm run dev` sirve /images/... desde la carpeta images del mundo.
 * En la construcción no hace falta: build_static_site copia las imágenes a la web.
 */
const worldImages = {
  name: 'vibe-world-images',
  /** @param {import('vite').ViteDevServer} server */
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      const dir = worldDir();
      if (!dir || !req.url?.startsWith('/images/')) return next();
      const imagesRoot = join(dir, 'images');
      const relativePath = decodeURIComponent(req.url.slice('/images/'.length).split('?')[0]);
      const file = normalize(join(imagesRoot, relativePath));
      if (!file.startsWith(imagesRoot + sep) || !existsSync(file) || !statSync(file).isFile()) return next();
      res.setHeader('Content-Type', MIME[extname(file).toLowerCase()] ?? 'application/octet-stream');
      createReadStream(file).pipe(res);
    });
  },
};

// https://astro.build/config
export default defineConfig({
  integrations: [mdx()],
  publicDir: 'public',
  vite: {
    plugins: [worldImages],
  },
});
