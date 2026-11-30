import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { HelmetProvider } from 'react-helmet-async';
import App from './App.tsx';
import { installImageFallback } from './lib/img';
import './fonts.css';
import './index.css';

installImageFallback();

// Static fallback meta (for non-JS crawlers) gives way to per-page tags from react-helmet-async.
document.querySelectorAll('[data-static-seo]').forEach((el) => el.remove());

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <HelmetProvider>
      <App />
    </HelmetProvider>
  </StrictMode>,
);
