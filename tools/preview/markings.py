# SPDX-License-Identifier: GPL-3.0-only
"""Rasterize the source model's athletic markings for antialiased distant views."""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw


def make(cache):
    # The actual white faces are several centimetres wide. At campus scale they
    # are subpixel. Draw them once on two 224 m square tiles before mipmapping.
    scene = json.loads((cache/'scene.json').read_text('utf-8'))
    ids = {i for i, (name, *_rest) in enumerate(scene['colors'])
           if name in {'运动场 · 白色标线', '一中·日晒白运动线', '一中·褪白训练线'}}
    size = 2048
    result = Image.new('L', (size, 2*size))
    for tile, start in enumerate([268., -352.]):
        sheet = Image.new('L', (size*4, size*4))
        draw = ImageDraw.Draw(sheet)
        count = 0
        for ob in scene['objects']:
            if not ids.intersection(ob['slots']):
                continue
            with np.load(cache/f"{ob['mesh']:04d}.npz") as data:
                f, v = data['f'], data['v']
                material = np.asarray(ob['slots'])[data['s']]
                f = f[np.isin(material, list(ids))]
            matrix = np.array(ob['matrix'])
            p = (v @ matrix[:, :3].T + matrix[:, 3])[f]
            mask = ((p[:, :, 2].max(axis=1) < .11) &
                    (p[:, :, 1].mean(axis=1) > start) &
                    (p[:, :, 1].mean(axis=1) < start + 224))
            triangles = (p[mask, :, :2] - [-112., start]) * (size*4/224)
            for t in triangles.reshape(-1, 6):
                draw.polygon(tuple(t), fill=255)
            count += len(triangles)
        assert count > 200
        result.paste(sheet.resize((size, size), Image.Resampling.BOX), (0, tile*size))
        print('Paint faces', tile, count)
    result.save(Path(__file__).resolve().parents[2]/'docs/model/paint.png', optimize=True)


if __name__ == '__main__':
    make(Path(sys.argv[1]))
