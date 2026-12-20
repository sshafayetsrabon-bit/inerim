# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Marketing site, product shop and built-in CMS for INERIM Interior (https://inerimbd.com). It uses React 19, Vite, Tailwind v4 and react-router v7. There is no Node server in production: the frontend is static, and the backend is one PHP file. It is hosted on cPanel/Apache.

## Commands

```bash
npm run dev      # Vite on :3000. Also serves the real PHP API via WebAssembly (see below)
npm run lint     # type-check only (tsc --noEmit). There is no ESLint and no test suite
npm run build    # vite build, then tsx scripts/prerender.ts (prerendered HTML + sitemap)
npm run preview  # serve dist/ (no PHP API)
npm run images   # write .avif copies of new/changed JPEGs in public/designs{,/sm} and public/products
```

- `CMS_URL=http://localhost:3000 npm run build` points prerender at a different CMS. The default is the live site, and it falls back to `src/lib/seed.ts` if the CMS can't be reached.
- `DISABLE_HMR=true npm run dev` turns off HMR and file watching.
- Delete `.cms-data/` to reset the local CMS data, including the admin password.

## Architecture

**Content flow.** `src/lib/cms.tsx` (`ContentProvider`/`useContent`) fetches `GET /api/index.php?r=content`. The result has five collections: `settings`, `products`, `posts`, `projects` and `colours`. Each one falls back to `SEED` from `src/lib/seed.ts` when the API is missing or returns nothing, so the site always renders. Types are in `src/lib/types.ts`. If you add a field to a collection, update the types, the seed, the admin forms (`src/admin/`) and, where it matters, prerender.

**Backend.** `public/api/index.php` handles routes through `?r=<route>`: content, status, setup, login, password, save, inquiry, inquiries, inquiry-update, inquiry-delete, upload, uploads and file. It stores JSON files with no database, in `INERIM_DATA_DIR`, which defaults to `<home>/inerim-data` outside `public_html` so deploys never wipe it. It keeps 30 rotating backups per collection. Admin auth uses a token stored in sessionStorage and sent as `Authorization: Bearer` / `X-Admin-Token`. Every site form (quote, booking, partnership, Colour Studio) posts to `?r=inquiry`.

**Dev API.** `cms-dev-server.ts` is a Vite plugin that runs `public/api/index.php` in `@php-wasm` (PHP 8.2) and re-reads the file on every request. PHP edits take effect without a restart, and dev uses exactly the production backend.

**Client state.** `src/lib/store.tsx` holds the quote list, the wishlist and toasts in localStorage. It has no server sync.

**Routing and code splitting.** Routes are defined in `src/App.tsx` (the `PAGES` table). Every page, including Home and `/admin`, is loaded on demand through route `lazy`. React Router keeps the old page on screen until the new chunk arrives, and `hydrateFallbackElement` shows the boot splash on the first load. Page chunks are prefetched when a link is hovered, touched or focused, and again in idle time after the page loads. When you add a route, update `PAGES` in `App.tsx` and both `buildPages` and `PAGE_SOURCE` in `scripts/prerender.ts`. Pages must not import each other's modules except for small shared ones (`NotFound`, `About`'s `Faq`); shared copy belongs in `src/lib/copy.ts`.

**Images.** Local photos are served as AVIF. `opt(src)` in `src/lib/img.ts` maps `/designs|products/*.jpg` to the `*.jpg.avif` copy, and a capture-phase error listener (installed in `main.tsx`) falls back to the JPEG. Wrap any new `<img src>` that may show a local photo in `opt()`. After adding or replacing a JPEG, run `npm run images`. Data and og:image URLs stay `.jpg`.

**Fonts.** Fonts are self-hosted: `src/fonts.css` and `public/fonts/` are copies of the Google Fonts files. Don't re-add the googleapis link.

**SEO and prerender.** Every page sets its meta and JSON-LD through `src/components/PageSEO.tsx` / `SEO.tsx`, built from `src/lib/schema.ts`. Page copy lives in `src/lib/copy.ts`. `scripts/prerender.ts` reuses `copy.ts`, `schema.ts`, `seed.ts` and `scenes.generated.ts` to write a static HTML file per route (`dist/shop.html`, `dist/shop/<slug>.html`, …) and `sitemap.xml`, written to both `dist/` and `public/`. Using Vite's manifest (`build.manifest`, deleted after prerender), it also adds `modulepreload` tags for each page's chunk, plus the hero image preload on `/`. `public/.htaccess` serves these `.html` files for clean URLs and falls back to the SPA. When you add a route, add it to both `App.tsx` and `prerender.ts`. Keep `public/llms.txt` factual: no promised guarantees, warranties or timelines.

**Colour Studio** (`src/pages/ColourStudio.tsx`, `src/lib/studio.ts`, `src/lib/studioRenderer.ts`). WebGL recolouring treats each pixel as albedo × light: light = luminance / the surface's `baseY`. It supports up to 8 zone masks, packed into the RGBA channels of two textures. Scene data is in `src/lib/scenes.generated.ts`, which is generated, so don't hand-edit it. Renders and masks live in `public/visualizer/`. The pipeline:
- `scripts/build_visualizer.py [--preview]`: local, classical masks (colour similarity, then region growing and a guided filter) from `public/designs/`. Previews go to `.visualizer-preview/`.
- `scripts/colab_build_visualizer.py` / `inerim_ai_mask_generator.ipynb`: SegFormer + SAM on a Colab GPU, which produces `visualizer-masks.zip`.
- `scripts/import_colab_masks.py`: unpacks that zip (from the repo root or `~/Downloads`) into the project.
- `scripts/build_channel_scene.py --src <folder>`: exact masks from the designer's D5 Material ID pass (no AI). It writes `src/lib/scenes.channels.generated.ts`; `src/lib/scenes.ts` merges both generated files into `SCENES`. The "Bedroom Suite" demo room comes from `map/bedroom/Scene 2` in the designer's "Final Design & All Map.zip".

**Path alias.** `@/` maps to the repo root, not `src/`.

## Deployment

`dist/` is committed on purpose because the cPanel host has no Node. To deploy, run `npm run build`, commit including `git add -f dist`, and push to `main`. cPanel Git Version Control then runs `.cpanel.yml`, which does `rsync --delete dist/ → /home/inerzipq/public_html/`. Work happens on the `dev` branch, and `main` is the deploy branch. Rebuild `dist/` before merging anything user-facing. `DEPLOYMENT_AND_GSC_SETUP.md` and `SEO_AEO_TECHNICAL_AUDIT.md` have more detail.

`client_*.txt` files are gitignored client notes and instructions from the client. They are not part of the site.
