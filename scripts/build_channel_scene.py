"""Colour Studio scenes built from the designer's render channels (no AI guessing).

The 3D renderer exports a Material ID pass: every material is drawn in one flat colour. A surface mask is just
"pixels whose Material ID colour belongs to this surface", so masks are exact, edge to edge, and stop where the
object in front begins. Edge pixels in the pass are anti-aliased blends of two IDs; each pixel is assigned to the
nearest ID colour at full resolution, and the downscale to web size turns those hard edges into smooth alpha.

Usage:
  python3 scripts/build_channel_scene.py --src "<folder with 'Scene 2.png' and 'Scene 2_MaterialID.png'>"

Writes public/visualizer/<id>.jpg, public/visualizer/<id>-<zone>.png and src/lib/scenes.channels.generated.ts.
"""
import argparse
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'public', 'visualizer')
TS_OUT = os.path.join(ROOT, 'src', 'lib', 'scenes.channels.generated.ts')
WEB_SIZE = 1600  # long side, same as the other Colour Studio rooms

# Material ID colours (RGB) per surface, read off the pass. Max 8 surfaces per room (renderer limit).
SCENES = [
    {
        'id': 'suite',
        'name': 'Bedroom Suite',
        'file': 'Scene 2',
        'product': None,
        'zones': [
            {'id': 'walls', 'label': 'Wall paint', 'kind': 'paint', 'ids': [(51, 204, 51)]},
            {'id': 'headboard', 'label': 'Headboard panels', 'kind': 'fabric',
             'ids': [(51, 102, 51), (204, 204, 153), (153, 102, 51), (204, 153, 51), (102, 153, 51), (153, 51, 204)]},
            {'id': 'bedding', 'label': 'Bed linen & pillows', 'kind': 'fabric', 'ids': [(51, 0, 51), (255, 102, 51), (255, 51, 204)]},
            {'id': 'cushions', 'label': 'Cushions', 'kind': 'fabric', 'ids': [(102, 0, 204)]},
            {'id': 'bedbase', 'label': 'Bed base', 'kind': 'fabric', 'ids': [(204, 255, 51)]},
            {'id': 'curtains', 'label': 'Curtains', 'kind': 'fabric', 'ids': [(255, 204, 204)]},
            {'id': 'rug', 'label': 'Rug', 'kind': 'fabric', 'ids': [(0, 153, 204)]},
            {'id': 'ceiling', 'label': 'Ceiling', 'kind': 'paint', 'ids': [(204, 204, 204), (204, 102, 0)]},
        ],
    },
]


def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def label_map(mid):
    """Index of the nearest palette colour for every pixel (palette = all ID colours that cover a real area)."""
    flat = mid.reshape(-1, 3).astype(np.int32)
    cols, counts = np.unique(flat, axis=0, return_counts=True)
    palette = cols[counts > flat.shape[0] * 0.00005]  # drops anti-aliased blends, keeps every real material
    labels = np.empty(flat.shape[0], np.int32)
    step = 1 << 18
    for s in range(0, flat.shape[0], step):
        chunk = flat[s:s + step]
        d = np.zeros((len(chunk), len(palette)), np.int32)
        for c in range(3):
            d += (chunk[:, c, None] - palette[None, :, c]) ** 2
        labels[s:s + step] = d.argmin(1)
    return labels.reshape(mid.shape[:2]), palette


def build(sc, src):
    beauty = Image.open(os.path.join(src, f"{sc['file']}.png")).convert('RGB')
    mid = np.asarray(Image.open(os.path.join(src, f"{sc['file']}_MaterialID.png")).convert('RGB'))
    if mid.shape[:2] != (beauty.height, beauty.width):
        raise SystemExit(f"{sc['file']}: Material ID size does not match the render")

    scale = WEB_SIZE / max(beauty.size)
    size = (round(beauty.width * scale), round(beauty.height * scale))
    web = beauty.resize(size, Image.Resampling.LANCZOS)
    web.save(os.path.join(OUT, f"{sc['id']}.jpg"), quality=86, optimize=True, progressive=True)
    lin = srgb_to_linear(np.asarray(web, np.float64) / 255)
    lum = lin @ np.array([0.2126, 0.7152, 0.0722])

    labels, palette = label_map(mid)
    keys = [tuple(int(v) for v in c) for c in palette]
    zones, taken = [], np.zeros(labels.shape, bool)
    for z in sc['zones']:
        missing = [c for c in z['ids'] if c not in keys]
        if missing:
            raise SystemExit(f"{sc['id']}/{z['id']}: Material ID colours not found: {missing}")
        hard = np.isin(labels, [keys.index(c) for c in z['ids']])
        if (hard & taken).any():
            raise SystemExit(f"{sc['id']}/{z['id']}: overlaps another surface")
        taken |= hard
        # box-filter downscale = anti-aliased edges at web size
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
        print(f"  {z['id']:<10} coverage {a.mean():.4f}  baseY {zones[-1]['baseY']}")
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
    ap.add_argument('--src', required=True, help="folder holding the render and its _MaterialID.png pass")
    args = ap.parse_args()
    meta = []
    for sc in SCENES:
        print(sc['id'])
        meta.append(build(sc, args.src))
    with open(TS_OUT, 'w', encoding='utf8') as f:
        f.write('// Generated by scripts/build_channel_scene.py from the designer\'s Material ID pass. Do not edit by hand.\n')
        f.write("import type { StudioScene } from './studio';\n\n")
        f.write('export const CHANNEL_SCENES: StudioScene[] = ' + json.dumps(meta, indent=2, ensure_ascii=False) + ';\n')
    print(f"Wrote {TS_OUT}")


if __name__ == '__main__':
    main()
