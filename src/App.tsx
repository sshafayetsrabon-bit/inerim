import { createBrowserRouter, matchPath, RouterProvider } from 'react-router';
import type { ComponentType } from 'react';
import { ContentProvider } from './lib/cms';
import { StoreProvider } from './lib/store';
import { SiteLayout } from './components/Layout';

/**
 * Each page is its own JS chunk, so the first visit only downloads the shared app code plus the page being opened.
 * React Router keeps the current page on screen until the next page's chunk has arrived, so there is no blank state
 * between pages. scripts/prerender.ts adds <link rel="modulepreload"> for the opened page's chunk to each HTML file,
 * and `prefetchPage` below fetches a page's chunk when a link to it is hovered, focused or touched.
 */
type Mod = Record<string, unknown>;
const page = (load: () => Promise<Mod>, name = 'default') => () => load().then((m) => ({ Component: m[name] as ComponentType }));

const PAGES: [string, () => Promise<Mod>, string?][] = [
  ['/', () => import('./pages/Home')],
  ['/projects', () => import('./pages/Projects'), 'ProjectsPage'],
  ['/projects/:slug', () => import('./pages/Projects'), 'ProjectDetail'],
  ['/services', () => import('./pages/Services')],
  ['/shop', () => import('./pages/Shop')],
  ['/shop/:slug', () => import('./pages/Product')],
  ['/quote', () => import('./pages/Quote')],
  ['/colour-studio', () => import('./pages/ColourStudio')],
  ['/pricing', () => import('./pages/Pricing')],
  ['/partnership', () => import('./pages/Partnership')],
  ['/journal', () => import('./pages/Journal'), 'JournalPage'],
  ['/journal/:slug', () => import('./pages/Journal'), 'PostPage'],
  ['/about', () => import('./pages/About')],
  ['/contact', () => import('./pages/Contact')],
];
const loadNotFound = () => import('./pages/NotFound');

// Shown while the very first page's code loads: the same splash index.html shows before the app starts.
const splash = (
  <div className="boot" aria-hidden="true">
    <b>
      INERIM<i>.</i>
    </b>
  </div>
);

const router = createBrowserRouter([
  {
    element: <SiteLayout />,
    hydrateFallbackElement: splash,
    children: [...PAGES.map(([path, load, name]) => ({ path, lazy: page(load, name) })), { path: '*', lazy: page(loadNotFound) }],
  },
  { path: '/admin', hydrateFallbackElement: splash, lazy: page(() => import('./admin/Admin')) },
]);

/** Starts downloading the code for the page at `href` (a same-site path). Safe to call repeatedly. */
export function prefetchPage(href: string) {
  const pathname = href.split(/[?#]/)[0];
  const hit = PAGES.find(([path]) => matchPath(path, pathname));
  hit?.[1]().catch(() => {});
}

function installPrefetch() {
  const onIntent = (e: Event) => {
    const a = (e.target as Element | null)?.closest?.('a[href^="/"]');
    if (a) prefetchPage(a.getAttribute('href')!);
  };
  for (const type of ['pointerover', 'focusin', 'touchstart']) document.addEventListener(type, onIntent, { passive: true, capture: true });

  // Once the opened page has fully loaded, fetch the main pages' code in the background so later clicks are instant.
  // Skipped when the visitor has asked to save data.
  const conn = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection;
  if (conn?.saveData) return;
  const idle = () => {
    const run = () => ['/', '/projects', '/services', '/shop', '/pricing', '/colour-studio', '/journal', '/contact'].forEach(prefetchPage);
    if ('requestIdleCallback' in window) window.requestIdleCallback(run, { timeout: 5000 });
    else setTimeout(run, 1000);
  };
  if (document.readyState === 'complete') setTimeout(idle, 3000);
  else window.addEventListener('load', () => setTimeout(idle, 3000), { once: true });
}
installPrefetch();

export default function App() {
  return (
    <ContentProvider>
      <StoreProvider>
        <RouterProvider router={router} />
      </StoreProvider>
    </ContentProvider>
  );
}
