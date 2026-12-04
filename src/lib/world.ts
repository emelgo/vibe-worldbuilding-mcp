/**
 * Lee un mundo de la carpeta en disco y lo prepara para las páginas.
 *
 * La carpeta del mundo llega en la variable de entorno VIBE_WORLD_DIR (la pone
 * la herramienta build_static_site) o en el fichero .vibe-world de la raíz del
 * proyecto (lo escribe la acción "dev"). No hacen falta enlaces simbólicos, así
 * que funciona igual en Windows, macOS y Linux.
 */
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { basename, extname, join, relative, resolve, sep } from 'node:path';
import { marked } from 'marked';

export interface Entry {
  slug: string;
  taxonomy: string;
  title: string;
  description: string;
  isStub: boolean;
  body: string;
  image?: string;
}

export interface Taxonomy {
  slug: string;
  title: string;
  description: string;
  body: string;
  entries: Entry[];
  image?: string;
}

export interface GalleryImage {
  src: string;
  title: string;
  category: string;
  link?: string;
}

export interface World {
  title: string;
  description: string;
  overview: string;
  taxonomies: Taxonomy[];
  entries: Entry[];
  images: GalleryImage[];
  headerImage?: string;
  atmosphereImage?: string;
  conceptImage?: string;
  favicon: string;
}

const IMAGE_EXTENSIONS = ['.png', '.jpg', '.jpeg', '.webp', '.gif'];

/** Carpeta del mundo activo. */
export function getWorldDir(): string {
  const fromEnv = process.env.VIBE_WORLD_DIR?.trim();
  if (fromEnv) return resolve(fromEnv);
  const pointer = join(process.cwd(), '.vibe-world');
  if (existsSync(pointer)) {
    const fromFile = readFileSync(pointer, 'utf-8').trim();
    if (fromFile) return resolve(fromFile);
  }
  throw new Error(
    'No hay ningún mundo activo. Usa la herramienta build_static_site (acción "build" o "dev") ' +
      'o define la variable de entorno VIBE_WORLD_DIR con la carpeta del mundo.'
  );
}

/** Lee un fichero de texto quitando el BOM y los finales de línea de Windows. */
function readText(path: string): string {
  return readFileSync(path, 'utf-8').replace(/^﻿/, '').replace(/\r\n?/g, '\n');
}

function splitFrontmatter(raw: string): { data: Record<string, string>; body: string } {
  const match = raw.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
  if (!match) return { data: {}, body: raw };
  const data: Record<string, string> = {};
  for (const line of match[1].split('\n')) {
    const idx = line.indexOf(':');
    if (idx <= 0) continue;
    const key = line.slice(0, idx).trim();
    const value = line
      .slice(idx + 1)
      .trim()
      .replace(/^["']|["']$/g, '')
      .replace(/\\+(["'])/g, '$1');
    data[key] = value;
  }
  return { data, body: match[2] };
}

function firstHeading(body: string): string | undefined {
  return body.match(/^# (.+)$/m)?.[1].trim();
}

function section(body: string, names: string[]): string {
  for (const name of names) {
    const re = new RegExp(`^## ${name}\\s*\\n([\\s\\S]*?)(?=^#{1,2} |$(?![\\s\\S]))`, 'm');
    const match = body.match(re);
    if (match && match[1].trim()) return match[1].trim();
  }
  return '';
}

function plainText(markdown: string, maxWords = 40): string {
  const text = markdown
    .replace(/^#.*$/gm, '')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/[*_`>]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  const words = text.split(' ');
  return words.length > maxWords ? `${words.slice(0, maxWords).join(' ')}…` : text;
}

/** "la-torre-del-sur" -> "La torre del sur" (solo si no hay un título mejor). */
export function humanize(slug: string): string {
  const text = slug.replace(/-/g, ' ').trim();
  return text.charAt(0).toUpperCase() + text.slice(1);
}

function cleanTaxonomyTitle(heading: string | undefined, slug: string): string {
  if (!heading) return humanize(slug);
  return (
    heading
      .replace(/\s*[:\-–—]\s*visi[oó]n general.*$/i, '')
      .replace(/\s*[:\-–—]\s*taxonomy overview$/i, '')
      .replace(/\s+overview$/i, '')
      .trim() || humanize(slug)
  );
}

function listDirs(path: string): string[] {
  if (!existsSync(path)) return [];
  return readdirSync(path).filter((name) => statSync(join(path, name)).isDirectory());
}

function listMarkdown(path: string): string[] {
  if (!existsSync(path)) return [];
  return readdirSync(path).filter((name) => name.toLowerCase().endsWith('.md'));
}

function imageUrl(worldDir: string, ...candidates: string[]): string | undefined {
  for (const candidate of candidates) {
    for (const ext of IMAGE_EXTENSIONS) {
      const file = join(worldDir, 'images', `${candidate}${ext}`);
      if (existsSync(file)) return `/images/${candidate}${ext}`;
    }
  }
  return undefined;
}

export const urls = {
  home: '/',
  gallery: '/gallery/',
  taxonomy: (taxonomy: string) => `/taxonomies/${encodeURIComponent(taxonomy)}/`,
  entry: (taxonomy: string, entry: string) =>
    `/taxonomies/${encodeURIComponent(taxonomy)}/entries/${encodeURIComponent(entry)}/`,
};

function loadEntry(worldDir: string, taxonomy: string, file: string): Entry {
  const slug = basename(file, extname(file));
  const { data, body } = splitFrontmatter(readText(join(worldDir, 'entries', taxonomy, file)));
  const title = data.title || firstHeading(body) || humanize(slug);
  const description =
    data.description || section(body, ['Visión general', 'Overview']) || body;
  return {
    slug,
    taxonomy,
    title,
    description: plainText(description, 30),
    isStub: data.article_type === 'stub',
    body,
    image: imageUrl(worldDir, `${taxonomy}/${slug}`),
  };
}

function sortEntries(entries: Entry[]): Entry[] {
  return entries.sort((a, b) =>
    a.isStub === b.isStub ? a.title.localeCompare(b.title, 'es') : a.isStub ? 1 : -1
  );
}

function loadImages(worldDir: string, taxonomies: Taxonomy[]): GalleryImage[] {
  const root = join(worldDir, 'images');
  const images: GalleryImage[] = [];
  const entryBySlug = new Map<string, Entry>();
  const taxonomyBySlug = new Map(taxonomies.map((t) => [t.slug, t]));
  for (const t of taxonomies) for (const e of t.entries) entryBySlug.set(`${t.slug}/${e.slug}`, e);

  const walk = (dir: string) => {
    if (!existsSync(dir)) return;
    for (const name of readdirSync(dir)) {
      const full = join(dir, name);
      if (statSync(full).isDirectory()) {
        walk(full);
        continue;
      }
      if (!IMAGE_EXTENSIONS.includes(extname(name).toLowerCase())) continue;
      const rel = relative(root, full).split(sep).join('/');
      const stem = basename(name, extname(name));
      if (stem === 'favicon') continue;
      const folder = rel.includes('/') ? rel.slice(0, rel.lastIndexOf('/')) : '';
      const entry = entryBySlug.get(`${folder}/${stem}`);
      const taxonomy = taxonomyBySlug.get(folder) ?? taxonomyBySlug.get(stem.replace(/-(taxonomy|overview)$/, ''));
      let link: string | undefined;
      let title = humanize(stem);
      let category = taxonomy?.title ?? 'General';
      if (stem.startsWith('world-overview')) {
        link = urls.home;
        category = 'Visión general';
        title = { header: 'Cabecera', atmosphere: 'Atmósfera', concept: 'Concepto' }[
          stem.replace('world-overview-', '')
        ] ?? title;
      } else if (entry) {
        link = urls.entry(entry.taxonomy, entry.slug);
        title = entry.title;
      } else if (taxonomy) {
        link = urls.taxonomy(taxonomy.slug);
        title = taxonomy.title;
      }
      images.push({ src: `/images/${rel}`, title, category, link });
    }
  };
  walk(root);
  return images.sort((a, b) =>
    a.category === b.category ? a.title.localeCompare(b.title, 'es') : a.category.localeCompare(b.category, 'es')
  );
}

let cache: World | undefined;

/** Carga el mundo entero (se cachea durante la construcción). */
export function loadWorld(): World {
  if (cache && !import.meta.env.DEV) return cache;
  const worldDir = getWorldDir();

  const overviewFile = join(worldDir, 'overview', 'world-overview.md');
  const overviewRaw = existsSync(overviewFile) ? splitFrontmatter(readText(overviewFile)) : { data: {}, body: '' };
  const title = overviewRaw.data.title || firstHeading(overviewRaw.body) || humanize(basename(worldDir).replace(/-\d{8}-\d{6}$/, ''));

  const taxonomySlugs = new Set<string>();
  const taxonomiesDir = join(worldDir, 'taxonomies');
  if (existsSync(taxonomiesDir)) {
    for (const file of readdirSync(taxonomiesDir)) {
      if (file.endsWith('-overview.md')) taxonomySlugs.add(file.replace(/-overview\.md$/, ''));
    }
  }
  for (const dir of listDirs(join(worldDir, 'entries'))) taxonomySlugs.add(dir);

  const taxonomies: Taxonomy[] = [...taxonomySlugs].map((slug) => {
    const file = join(taxonomiesDir, `${slug}-overview.md`);
    const { body } = existsSync(file) ? splitFrontmatter(readText(file)) : { body: '' };
    const entries = sortEntries(
      listMarkdown(join(worldDir, 'entries', slug)).map((f) => loadEntry(worldDir, slug, f))
    );
    return {
      slug,
      title: cleanTaxonomyTitle(firstHeading(body), slug),
      description: plainText(section(body, ['Descripción', 'Description']), 45),
      body,
      entries,
      image: imageUrl(worldDir, `${slug}-taxonomy`, `${slug}/${slug}-overview`, `${slug}-overview`),
    };
  });
  taxonomies.sort((a, b) => a.title.localeCompare(b.title, 'es'));

  const world: World = {
    title,
    description: plainText(overviewRaw.body, 30),
    overview: overviewRaw.body,
    taxonomies,
    entries: taxonomies.flatMap((t) => t.entries),
    images: [],
    headerImage: imageUrl(worldDir, 'world-overview-header'),
    atmosphereImage: imageUrl(worldDir, 'world-overview-atmosphere'),
    conceptImage: imageUrl(worldDir, 'world-overview-concept'),
    favicon: imageUrl(worldDir, 'favicon') ?? '/favicon.png',
  };
  world.images = loadImages(worldDir, taxonomies);
  cache = world;
  return world;
}

function escapeRegExp(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

/**
 * Convierte Markdown en HTML. Quita el primer título (la página ya lo muestra)
 * y, si se le pasan entradas, enlaza la primera mención de cada una.
 */
export function renderMarkdown(markdown: string, options: { linkEntries?: Entry[]; self?: Entry } = {}): string {
  const withoutTitle = markdown.replace(/^\s*# .+\n?/, '');
  let html = marked.parse(withoutTitle, { async: false, gfm: true }) as string;
  const candidates = (options.linkEntries ?? [])
    .filter((e) => !(options.self && e.slug === options.self.slug && e.taxonomy === options.self.taxonomy))
    .filter((e) => e.title.length > 2)
    .sort((a, b) => b.title.length - a.title.length);
  if (candidates.length === 0) return html;

  const linked = new Set<string>();
  let insideLink = 0;
  let insideHeading = 0;
  html = html
    .split(/(<[^>]+>)/)
    .map((part) => {
      if (part.startsWith('<')) {
        if (/^<a[\s>]/i.test(part)) insideLink++;
        else if (/^<\/a>/i.test(part)) insideLink = Math.max(0, insideLink - 1);
        else if (/^<h[1-6][\s>]/i.test(part)) insideHeading++;
        else if (/^<\/h[1-6]>/i.test(part)) insideHeading = Math.max(0, insideHeading - 1);
        return part;
      }
      if (insideLink || insideHeading || !part.trim()) return part;
      let text = part;
      for (const entry of candidates) {
        const key = `${entry.taxonomy}/${entry.slug}`;
        if (linked.has(key)) continue;
        const re = new RegExp(`(?<![\\p{L}\\p{N}])${escapeRegExp(entry.title)}(?![\\p{L}\\p{N}])`, 'u');
        if (re.test(text)) {
          text = text.replace(re, (m) => `<a class="auto-link" href="${urls.entry(entry.taxonomy, entry.slug)}">${m}</a>`);
          linked.add(key);
        }
      }
      return text;
    })
    .join('');
  return html;
}

/** Entradas que mencionan a esta por su nombre exacto. */
export function backlinks(world: World, target: Entry): Entry[] {
  const re = new RegExp(`(?<![\\p{L}\\p{N}])${escapeRegExp(target.title)}(?![\\p{L}\\p{N}])`, 'u');
  return world.entries.filter(
    (e) => !(e.slug === target.slug && e.taxonomy === target.taxonomy) && re.test(e.body)
  );
}
