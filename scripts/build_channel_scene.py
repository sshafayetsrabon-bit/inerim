"""Colour Studio rooms, built from the designer's render channels (no AI guessing).

The renderer (D5) exports a Material ID pass: every material is drawn in one flat colour. A surface mask is "pixels
whose Material ID colour belongs to this surface", so masks are exact, edge to edge, and stop where the object in
front begins. Edge pixels in the pass are anti-aliased blends of two IDs; they are assigned to the nearest real ID
colour at full resolution, and the box-filter downscale to web size turns those hard edges into smooth alpha.

The pass is per material, not per object: when one material is also used somewhere unrelated (a ceiling beam that
shares the fluted panel's finish), a zone can carry a `box` (fractions of width/height) that limits it to one area.

Usage:
  python3 scripts/build_channel_scene.py --src "<unzipped 'Final Design & All Map.zip'>/map" [--preview DIR]

Writes public/visualizer/<id>.jpg, public/visualizer/<id>-<zone>.png and src/lib/scenes.generated.ts.
With --preview, also writes DIR/<id>.jpg with every mask in its own colour, for checking gaps and spill.
"""
import argparse
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'public', 'visualizer')
TS_OUT = os.path.join(ROOT, 'src', 'lib', 'scenes.generated.ts')
WEB_SIZE = 1600  # long side
MAX_ZONES = 8    # renderer limit (two RGBA mask textures)

# The two kitchens share the same materials, so they share Material ID colours.
KITCHEN = [
    {'id': 'upper', 'label': 'Upper shutters', 'kind': 'gloss', 'ids': [(255, 204, 204)], 'box': (0, 0, 1, 0.6)},
    {'id': 'base', 'label': 'Base shutters', 'kind': 'paint', 'ids': [(204, 51, 255)]},
    {'id': 'counter', 'label': 'Countertop & backsplash', 'kind': 'gloss', 'ids': [(51, 204, 0)]},
    {'id': 'walls', 'label': 'Wall paint', 'kind': 'paint', 'ids': [(51, 51, 255)]},
    {'id': 'ceiling', 'label': 'Ceiling', 'kind': 'paint', 'ids': [(153, 0, 0)]},
    {'id': 'ceilingwood', 'label': 'Wooden ceiling panel', 'kind': 'wood', 'ids': [(102, 255, 0)]},
    {'id': 'door', 'label': 'Door', 'kind': 'wood', 'ids': [(255, 153, 0)]},
    {'id': 'trims', 'label': 'Wood trims', 'kind': 'wood', 'ids': [(0, 51, 0)]},
]

SCENES = [
    {
        'id': 'kitchen', 'name': 'Kitchen', 'file': 'kitchen/Scene 2',
        'product': {'slug': 'u-shaped-modular-kitchen', 'label': 'U-shaped Modular Kitchen'},
        'zones': KITCHEN,
    },
    {
        'id': 'kitchen-island', 'name': 'Kitchen Island', 'file': 'kitchen/Scene 3',
        'product': {'slug': 'u-shaped-modular-kitchen', 'label': 'U-shaped Modular Kitchen'},
        'zones': KITCHEN,
    },
    {
        'id': 'lounge', 'name': 'TV Lounge', 'file': 'common/Scene 1_1',
        'product': {'slug': 'tv-wall-unit', 'label': 'TV Wall Unit'},
        'zones': [
            {'id': 'tvwall', 'label': 'TV wall panels', 'kind': 'paint', 'ids': [(204, 255, 255)]},
            {'id': 'console', 'label': 'TV console & display unit', 'kind': 'gloss', 'ids': [(255, 51, 51)]},
            {'id': 'fluted', 'label': 'Fluted panel', 'kind': 'wood', 'ids': [(255, 255, 51)], 'box': (0.5, 0.15, 1, 1)},
            {'id': 'ceiling', 'label': 'Ceiling', 'kind': 'paint', 'ids': [(0, 0, 204)]},
            {'id': 'curtains', 'label': 'Curtains', 'kind': 'fabric', 'ids': [(102, 153, 255)]},
            {'id': 'sofa', 'label': 'Sofa', 'kind': 'fabric', 'ids': [(102, 0, 204), (0, 153, 204), (255, 102, 204), (153, 255, 51)]},
            {'id': 'cushions', 'label': 'Cushions', 'kind': 'fabric', 'ids': [(204, 153, 255), (102, 0, 51)]},
            {'id': 'rug', 'label': 'Rug', 'kind': 'fabric', 'ids': [(204, 102, 51)]},
        ],
    },
    {
        'id': 'dining', 'name': 'Dining & Crockery', 'file': 'common/Scene 6_1',
        'product': {'slug': 'glass-crockery-unit', 'label': 'Glass Crockery Unit'},
        'zones': [
            {'id': 'cabinet', 'label': 'Crockery cabinet', 'kind': 'gloss', 'ids': [(255, 255, 51)], 'box': (0.185, 0.15, 1, 1)},
            {'id': 'panels', 'label': 'Wall panelling', 'kind': 'paint', 'ids': [(255, 153, 153), (255, 102, 51)]},
            {'id': 'fluted', 'label': 'Fluted backsplash', 'kind': 'wood', 'ids': [(204, 204, 102), (255, 0, 204)], 'box': (0, 0.3, 1, 1)},
            {'id': 'chairs', 'label': 'Dining chairs', 'kind': 'fabric', 'ids': [(102, 255, 0), (204, 102, 255)]},
            {'id': 'rug', 'label': 'Rug', 'kind': 'fabric', 'ids': [(102, 51, 255)]},
            {'id': 'curtains', 'label': 'Curtains', 'kind': 'fabric', 'ids': [(102, 153, 255)]},
            {'id': 'ceiling', 'label': 'Ceiling', 'kind': 'paint', 'ids': [(0, 0, 204)]},
        ],
    },
    {
        'id': 'bedroom-tv', 'name': 'Bedroom TV Wall', 'file': 'bedroom/Scene 10',
        'product': {'slug': 'tv-wall-unit', 'label': 'TV Wall Unit'},
        'zones': [
            {'id': 'panels', 'label': 'Wall panelling', 'kind': 'paint', 'ids': [(204, 255, 153), (51, 204, 51)]},
            {'id': 'moulding', 'label': 'Moulding trims', 'kind': 'gloss', 'ids': [(255, 0, 153)]},
            {'id': 'console', 'label': 'TV console', 'kind': 'gloss', 'ids': [(51, 153, 51)]},
            {'id': 'wardrobe', 'label': 'Wardrobe', 'kind': 'gloss', 'ids': [(153, 255, 51), (153, 51, 51)]},
            {'id': 'doors', 'label': 'Doors', 'kind': 'wood', 'ids': [(153, 102, 204), (102, 102, 204)]},
            {'id': 'ceiling', 'label': 'Ceiling', 'kind': 'paint', 'ids': [(204, 204, 204), (204, 102, 0)]},
        ],
    },
    {
        'id': 'wardrobe', 'name': 'Wardrobe Wall', 'file': 'bedroom/Scene 5',
        'product': {'slug': 'gloss-wardrobe-display-niche', 'label': 'Gloss Wardrobe with Display Niche'},
        'zones': [
            {'id': 'shutters', 'label': 'Wardrobe shutters', 'kind': 'gloss', 'ids': [(102, 51, 204)]},
            {'id': 'shelves', 'label': 'Open shelves & study unit', 'kind': 'wood', 'ids': [(51, 153, 51)]},
            {'id': 'walls', 'label': 'Wall paint', 'kind': 'paint', 'ids': [(51, 204, 51)]},
            {'id': 'curtains', 'label': 'Curtains', 'kind': 'fabric', 'ids': [(255, 204, 204)]},
            {'id': 'door', 'label': 'Door', 'kind': 'wood', 'ids': [(153, 102, 204), (102, 102, 204)]},
            {'id': 'ceiling', 'label': 'Ceiling', 'kind': 'paint', 'ids': [(204, 204, 204), (204, 102, 0)]},
        ],
    },
]

CHECK_COLOURS = [(230, 30, 30), (30, 90, 230), (240, 200, 0), (200, 0, 200), (0, 200, 80), (255, 120, 0), (0, 200, 220), (140, 90, 255)]


def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def label_map(mid):
    """Palette index for every pixel. Exact matches first; anti-aliased blends go to the nearest palette colour."""
    flat = mid.reshape(-1, 3).astype(np.int32)
    key = (flat[:, 0] << 16) | (flat[:, 1] << 8) | flat[:, 2]
    keys, counts = np.unique(key, return_counts=True)
    pkeys = keys[counts > flat.shape[0] * 0.00005]  # drops blends, keeps every real material
    palette = np.stack([pkeys >> 16, (pkeys >> 8) & 255, pkeys & 255], 1)
    idx = np.searchsorted(pkeys, key)
    idx = np.clip(idx, 0, len(pkeys) - 1)
    exact = pkeys[idx] == key
    labels = np.where(exact, idx, -1)
    rest = np.flatnonzero(~exact)
    step = 1 << 17
    for s in range(0, len(rest), step):
        part = rest[s:s + step]
        d = np.zeros((len(part), len(palette)), np.int32)
        for c in range(3):
            d += (flat[part, c, None] - palette[None, :, c]) ** 2
        labels[part] = d.argmin(1)
    return labels.reshape(mid.shape[:2]), [tuple(int(v) for v in c) for c in palette]


def build(sc, src, preview):
    if len(sc['zones']) > MAX_ZONES:
        raise SystemExit(f"{sc['id']}: more than {MAX_ZONES} surfaces")
    beauty = Image.open(os.path.join(src, f"{sc['file']}.png")).convert('RGB')
    mid = np.asarray(Image.open(os.path.join(src, f"{sc['file']}_MaterialID.png")).convert('RGB'))
    H, W = mid.shape[:2]
    if (H, W) != (beauty.height, beauty.width):
        raise SystemExit(f"{sc['file']}: Material ID size does not match the render")

    scale = WEB_SIZE / max(beauty.size)
    size = (round(beauty.width * scale), round(beauty.height * scale))
    web = beauty.resize(size, Image.Resampling.LANCZOS)
    web.save(os.path.join(OUT, f"{sc['id']}.jpg"), quality=86, optimize=True, progressive=True)
    lin = srgb_to_linear(np.asarray(web, np.float64) / 255)
    lum = lin @ np.array([0.2126, 0.7152, 0.0722])

    labels, keys = label_map(mid)
    zones, taken = [], np.zeros(labels.shape, bool)
    check = np.asarray(web, np.float64)
    for k, z in enumerate(sc['zones']):
        missing = [c for c in z['ids'] if c not in keys]
        if missing:
            raise SystemExit(f"{sc['id']}/{z['id']}: Material ID colours not found: {missing}")
        hard = np.isin(labels, [keys.index(c) for c in z['ids']])
        if 'box' in z:
            x0, y0, x1, y1 = z['box']
            inside = np.zeros_like(hard)
            inside[round(y0 * H):round(y1 * H), round(x0 * W):round(x1 * W)] = True
            hard &= inside
        if not hard.any():
            raise SystemExit(f"{sc['id']}/{z['id']}: empty mask")
        if (hard & taken).any():
            raise SystemExit(f"{sc['id']}/{z['id']}: overlaps another surface")
        taken |= hard
        alpha = Image.fromarray(hard.astype(np.uint8) * 255).resize(size, Image.Resampling.BOX)
        Image.merge('LA', (Image.new('L', size, 255), alpha)).save(os.path.join(OUT, f"{sc['id']}-{z['id']}.png"), optimize=True)
        a = np.asarray(alpha, np.float64) / 255
        w = max(a.sum(), 1e-5)
        zones.append({
            'id': z['id'],
            'label': z['label'],
            'kind': z['kind'],
            'mask': f"/visualizer/{sc['id']}-{z['id']}.png",
            'baseY': round(float((lum * a).sum() / w), 4),
            'baseRgb': [round(float((lin[..., c] * a).sum() / w), 4) for c in range(3)],
            'coverage': round(float(a.mean()), 4),
        })
        check = check * (1 - a[..., None] * 0.7) + np.array(CHECK_COLOURS[k]) * a[..., None] * 0.7
        print(f"  {z['id']:<12} coverage {a.mean():.4f}  baseY {zones[-1]['baseY']}")
    if preview:
        Image.fromarray(check.clip(0, 255).astype(np.uint8)).save(os.path.join(preview, f"{sc['id']}.jpg"), quality=88)
    return {
        'id': sc['id'],
        'name': sc['name'],
        'image': f"/visualizer/{sc['id']}.jpg",
        'width': size[0],
        'height': size[1],
        'product': sc['product'],
        'zones': zones,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, help="the zip's map/ folder (renders and their _MaterialID.png passes)")
    ap.add_argument('--preview', help='folder for colour-coded mask check images')
    ap.add_argument('--only', help='rebuild one room id (keeps the others in the scene file unchanged)')
    args = ap.parse_args()
    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
    meta = []
    for sc in SCENES:
        if args.only and sc['id'] != args.only:
            continue
        print(sc['id'])
        meta.append(build(sc, args.src, args.preview))
    if args.only:
        print('--only: scene file not rewritten')
        return
    with open(TS_OUT, 'w', encoding='utf8') as f:
        f.write("// Generated by scripts/build_channel_scene.py from the designer's Material ID passes. Do not edit by hand.\n")
        f.write("import type { StudioScene } from './studio';\n\n")
        f.write('export const SCENES: StudioScene[] = ' + json.dumps(meta, indent=2, ensure_ascii=False) + ';\n')
    print(f"Wrote {TS_OUT}")


if __name__ == '__main__':
    main()
