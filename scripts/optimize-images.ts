/**
 * Writes an AVIF copy next to every JPEG in public/designs, public/designs/sm and public/products:
 *   d17.jpg -> d17.jpg.avif
 *
 * Same pixel size as the original, typically 55-65% smaller. The site asks for the .avif first (src/lib/img.ts) and
 * falls back to the original JPEG if the browser can't show AVIF or the .avif is missing, so a new JPEG added without
 * running this still works, just slower.
 *
 *   npm run images          # only new or changed images
 *   npm run images -- --force
 */
import fs from 'fs';
import os from 'os';
import path from 'path';
import { fileURLToPath } from 'url';
import sharp from 'sharp';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIRS = ['public/designs', 'public/designs/sm', 'public/products'].map((d) => path.join(root, d));
const force = process.argv.includes('--force');

const jobs: { src: string; out: string }[] = [];
for (const dir of DIRS) {
  for (const name of fs.readdirSync(dir).sort()) {
    if (!/\.jpe?g$/i.test(name)) continue;
    const src = path.join(dir, name);
    jobs.push({ src, out: `${src}.avif` });
  }
}
const todo = jobs.filter(({ src, out }) => force || !fs.existsSync(out) || fs.statSync(out).mtimeMs < fs.statSync(src).mtimeMs);

// The AVIF encoder uses about one core per image, so encode several at once.
sharp.concurrency(1);
let next = 0;
const worker = async () => {
  while (next < todo.length) {
    const { src, out } = todo[next++];
    const tmp = `${out}.tmp`;
    await sharp(src).rotate().avif({ quality: 55, effort: 4 }).toFile(tmp);
    fs.renameSync(tmp, out); // never leave a half-written .avif behind if interrupted
    process.stdout.write('.');
  }
};
await Promise.all(Array.from({ length: Math.max(1, os.cpus().length - 1) }, worker));

const total = (k: 'src' | 'out') => jobs.reduce((n, j) => n + fs.statSync(j[k]).size, 0) / 1e6;
console.log(`\n[images] ${todo.length} AVIF written. JPEG ${total('src').toFixed(1)} MB -> AVIF ${total('out').toFixed(1)} MB`);
