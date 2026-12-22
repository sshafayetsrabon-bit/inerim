import { useEffect, useRef, useState } from 'react';
import { useIsTouch } from './ui';

type Mode = 'default' | 'link' | 'label';

/**
 * Round cursor: a small dot that grows into a ring over links and into a teal label ("View", "Open") over
 * [data-cursor] elements. Its position is written straight from the pointer event (no spring, no React render per
 * move), so it sits exactly under the hand. Only the size/colour change is animated, with CSS.
 */
export function Cursor() {
  const touch = useIsTouch();
  const ref = useRef<HTMLDivElement>(null);
  const [mode, setMode] = useState<Mode>('default');
  const [label, setLabel] = useState('');
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (touch) return;
    const move = (e: PointerEvent) => {
      const el = ref.current;
      if (el) el.style.transform = `translate3d(${e.clientX}px, ${e.clientY}px, 0)`;
      setVisible(true); // no re-render once it is already true
    };
    // the hover state only needs checking when the pointer enters a new element
    const over = (e: PointerEvent) => {
      const t = e.target as Element | null;
      const lab = t?.closest?.<HTMLElement>('[data-cursor]');
      if (lab) {
        setLabel(lab.dataset.cursor || '');
        setMode('label');
      } else setMode(t?.closest?.('a,button,input,label,select,textarea,[role=button]') ? 'link' : 'default');
    };
    const leave = () => setVisible(false);
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('pointerover', over, { passive: true });
    document.documentElement.addEventListener('pointerleave', leave);
    return () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerover', over);
      document.documentElement.removeEventListener('pointerleave', leave);
    };
  }, [touch]);

  if (touch) return null;
  const size = mode === 'label' ? 96 : mode === 'link' ? 56 : 14;
  return (
    <>
      <div
        ref={ref}
        className={`pointer-events-none fixed left-0 top-0 z-[90] transition-opacity duration-200 ${visible ? 'opacity-100' : 'opacity-0'} ${
          mode === 'label' ? '' : 'mix-blend-difference'
        }`}
        style={{ transform: 'translate3d(-200px, -200px, 0)' }}
        aria-hidden
      >
        <div
          className={`flex -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full border-solid border-white transition-[width,height,background-color,border-width] duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] ${
            mode === 'default' ? 'bg-white' : mode === 'label' ? 'bg-teal' : 'border bg-transparent'
          }`}
          style={{ width: size, height: size }}
        >
          {mode === 'label' && <span className="text-[11px] font-bold uppercase tracking-widest text-white">{label}</span>}
        </div>
      </div>
      <style>{`@media (pointer: fine){ *{cursor:none !important} }`}</style>
    </>
  );
}
