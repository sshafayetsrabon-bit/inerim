/**
 * Smaller images without changing any markup: local renders and product photos have an AVIF copy next to them
 * (d17.jpg -> d17.jpg.avif, made by scripts/optimize-images.ts). `opt()` points an <img> at that copy, and
 * `installImageFallback()` swaps back to the original JPEG if the browser can't show AVIF or the copy is missing.
 * Anything else (CMS uploads, external URLs, PNG masks) is returned unchanged.
 */
const LOCAL_JPG = /^\/(?:designs|products)\/[^?#]+\.jpe?g$/i;

export const opt = <T extends string | null | undefined>(src: T): T => (src && LOCAL_JPG.test(src) ? (`${src}.avif` as T) : src);

export function installImageFallback() {
  document.addEventListener(
    'error',
    (e) => {
      const el = e.target;
      if (!(el instanceof HTMLImageElement)) return;
      const src = el.getAttribute('src') || '';
      if (src.endsWith('.avif') && LOCAL_JPG.test(src.slice(0, -5))) el.src = src.slice(0, -5);
    },
    true, // error events don't bubble, so listen in the capture phase
  );
}
