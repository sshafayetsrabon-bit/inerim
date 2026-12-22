import { useEffect, useRef, useState } from 'react';
import { useIsTouch } from './ui';

/**
 * The system cursor stays as it is. Over [data-cursor] elements a small label bubble ("View", "Open") appears next to
 * it. The bubble is positioned straight from the pointer event (no spring, no React render per move), so it never lags.
 */
export function Cursor() {
  const touch = useIsTouch();
  const ref = useRef<HTMLDivElement>(null);
  const [label, setLabel] = useState('');
  const [shown, setShown] = useState(false);

  useEffect(() => {
    if (touch) return;
    const move = (e: PointerEvent) => {
      const el = ref.current;
      if (el) el.style.transform = `translate3d(${e.clientX}px, ${e.clientY}px, 0)`;
    };
    // the label only needs checking when the pointer enters a new element
    const over = (e: PointerEvent) => {
      const lab = (e.target as Element | null)?.closest?.<HTMLElement>('[data-cursor]');
      if (lab) setLabel(lab.dataset.cursor || '');
      setShown(!!lab);
    };
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('pointerover', over, { passive: true });
    return () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerover', over);
    };
  }, [touch]);

  if (touch) return null;
  return (
    <div ref={ref} className="pointer-events-none fixed left-0 top-0 z-[90]" style={{ transform: 'translate3d(-200px, -200px, 0)' }} aria-hidden>
      <div
        className={`ml-4 mt-4 flex h-16 w-16 items-center justify-center rounded-full bg-teal text-[10px] font-bold uppercase tracking-widest text-white shadow-lg transition-[opacity,scale] duration-200 ease-out ${
          shown ? 'scale-100 opacity-100' : 'scale-50 opacity-0'
        }`}
      >
        {label}
      </div>
    </div>
  );
}
