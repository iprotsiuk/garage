#!/usr/bin/env python3
"""Lines a 3D scan up with the car's coordinates, so that parts can be modeled to it. Needs: pip install trimesh numpy pillow

  scan.py look SCAN.glb OUT_FOLDER [--at X,Y,Z --size S]
      Pictures from the top, front, back, left and right with a grid, to read coordinates off. --at and --size show a smaller piece, S wide.
  scan.py fit SCAN.glb OUT.glb --fl X,Y,Z --fr X,Y,Z --rl X,Y,Z --rr X,Y,Z --wheelbase CM --hub CM [--hub-rear CM]
      The points are the middles of the four wheels on the outside (front left, front right, rear left, rear right, seen from the driver's seat),
      in the scan's own coordinates. --hub: height of the middle of the front wheel above the ground, off the scan or a little less than half the tire's height.
      OUT.glb is in app units: 1 = 10 cm, x to the car's left, y up, z forward, 0 at the middle of the front axle on the ground.
      Blender imports it with z up and y to the rear, and exports models the same way back.

Scans stay on your computer. Never commit them: they show plates, streets, and what is in the car."""
import argparse, os
import numpy as np, trimesh
from PIL import Image, ImageDraw

p3 = lambda s: np.array([float(v) for v in s.split(',')])


def points(path, n=3_000_000):
    """Points on the surface of the scan, with their colors."""
    rng, P, C = np.random.default_rng(0), [], []
    parts = [m for m in trimesh.load(path, force='scene').dump() if isinstance(m, trimesh.Trimesh) and len(m.faces)]
    area = sum(m.area for m in parts)
    for m in parts:
        k = max(1, int(n * m.area / area))
        f = rng.choice(len(m.faces), k, p=m.area_faces / m.area)
        a, b = rng.random(k), rng.random(k)
        a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
        w = np.stack([1 - a - b, a, b], 1)[:, :, None]
        t = m.faces[f]
        P.append((m.vertices[t] * w).sum(1))
        mat, uv, col = getattr(m.visual, 'material', None), getattr(m.visual, 'uv', None), None
        img = getattr(mat, 'baseColorTexture', None) or getattr(mat, 'image', None)
        if uv is not None and img is not None:
            T, q = np.asarray(img.convert('RGB')), (uv[t] * w).sum(1) % 1
            col = T[((1 - q[:, 1]) * (T.shape[0] - 1)).astype(int), (q[:, 0] * (T.shape[1] - 1)).astype(int)]
        elif m.visual.kind == 'vertex':
            col = m.visual.vertex_colors[t[:, 0], :3]
        if col is None:                                                          # no colors: shade by direction
            col = np.repeat((90 + 130 * np.abs(m.face_normals[f] @ [.3, .8, .5])).clip(0, 255)[:, None], 3, 1)
        C.append(col.astype(np.uint8))
    return np.concatenate(P), np.concatenate(C)


def look(a):
    P, C = points(a.scan)
    if a.at:
        keep = (np.abs(P - p3(a.at)) < a.size / 2).all(1)
        P, C = P[keep], C[keep]
        if not len(P):
            raise SystemExit('nothing of the scan is there')
    os.makedirs(a.out, exist_ok=True)
    print('the scan goes from', P.min(0).round(3), 'to', P.max(0).round(3))
    # name: which way the picture's right and up point. The nearest surface is drawn last
    for name, r, u in [('top', (1, 0, 0), (0, 0, -1)), ('from_plus_z', (1, 0, 0), (0, 1, 0)), ('from_minus_z', (-1, 0, 0), (0, 1, 0)), ('from_plus_x', (0, 0, -1), (0, 1, 0)), ('from_minus_x', (0, 0, 1), (0, 1, 0))]:
        r, u = np.array(r), np.array(u)
        x, y, z = P @ r, P @ u, P @ np.cross(r, u)
        s = 1400 / max(np.ptp(x), np.ptp(y), 1e-9)
        W, H = int(np.ptp(x) * s) + 1, int(np.ptp(y) * s) + 1
        im, o = np.full((H, W, 3), 40, np.uint8), np.argsort(z)
        im[((y.max() - y) * s).astype(int)[o], ((x - x.min()) * s).astype(int)[o]] = C[o]
        im = Image.fromarray(im)
        d, span = ImageDraw.Draw(im), max(np.ptp(x), np.ptp(y))
        step = min([k * 10. ** e for e in range(-4, 5) for k in (1, 2, 5)], key=lambda v: abs(span / v - 12))
        for axis, lo, hi in ((r, x.min(), x.max()), (u, y.min(), y.max())):
            sign, label = int(axis.sum()), 'xyz'[int(np.abs(axis).argmax())]
            for v in np.arange(np.ceil(lo / step), np.floor(hi / step) + 1) * step:
                q = int((v - x.min()) * s) if axis is r else int((y.max() - v) * s)
                d.line([(q, 0), (q, H)] if axis is r else [(0, q), (W, q)], fill=(255, 210, 0), width=1)
                d.text((q + 3, 2) if axis is r else (3, q + 1), f'{label} {sign * v:g}', fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        im.save(f'{a.out}/{name}.png')
    print('pictures in', a.out)


def fit(a):
    fl, fr, rl, rr = (p3(v) for v in (a.fl, a.fr, a.rl, a.rr))
    front, rear = (fl + fr) / 2, (rl + rr) / 2
    unit = lambda v: v / np.linalg.norm(v)
    z = unit(front - rear)
    x = (fl - fr) + (rl - rr)
    x = unit(x - z * (x @ z))
    y = np.cross(z, x)
    s = a.wheelbase / 10 / np.linalg.norm(front - rear)
    hf, hr = a.hub / 10, (a.hub_rear or a.hub) / 10
    t = np.arcsin((hf - hr) / (a.wheelbase / 10))                                # wheels of two sizes: the ground isn't parallel to the line between the axles
    tilt = np.array([[1, 0, 0], [0, np.cos(t), np.sin(t)], [0, -np.sin(t), np.cos(t)]])
    R = tilt @ np.stack([x, y, z])
    M = np.eye(4)
    M[:3, :3] = s * R
    M[:3, 3] = np.array([0, hf, 0]) - s * R @ front
    q = {k: M[:3, :3] @ v + M[:3, 3] for k, v in dict(fl=fl, fr=fr, rl=rl, rr=rr).items()}
    print(f'scale: the scan was {(s * 10 / 100 - 1) * -100:+.1f} % off, if it was in meters')
    print(f"compare with the published track, which is a little smaller: front wheels, outside to outside at the middle, {(q['fl'] - q['fr'])[0] * 10:.1f} cm; rear wheels {(q['rl'] - q['rr'])[0] * 10:.1f} cm")
    print(f"left against right wheelbase: {((q['fl'] - q['rl'])[2] - (q['fr'] - q['rr'])[2]) * 10:+.1f} cm, twist: {((q['fl'] - q['fr'])[1] - (q['rl'] - q['rr'])[1]) * 10:+.1f} cm")
    print('More than 2 cm off anywhere: pick the points again, or scan again.')
    if np.linalg.norm(fl - fr) == 0 or y @ [0, 1, 0] < .5:
        raise SystemExit('STOPPED: up would not be up. Left and right, or front and rear, are swapped')
    scene = trimesh.load(a.scan, force='scene')
    scene.apply_transform(M)
    scene.export(a.out)
    print('wrote', a.out)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    do = a.add_subparsers(dest='do', required=True)
    b = do.add_parser('look')
    b.add_argument('--at')
    b.add_argument('--size', type=float, default=1)
    c = do.add_parser('fit')
    for k in ('fl', 'fr', 'rl', 'rr'):
        c.add_argument('--' + k, required=True)
    c.add_argument('--wheelbase', type=float, required=True)
    c.add_argument('--hub', type=float, required=True)
    c.add_argument('--hub-rear', type=float)
    for q in (b, c):
        q.add_argument('scan')
        q.add_argument('out')
    # a point that starts with a minus would be taken for an option
    import sys
    v = sys.argv[1:]
    v = [f'{v[i]}={v[i + 1]}' if v[i] in ('--fl', '--fr', '--rl', '--rr', '--at') and i + 1 < len(v) else None if i and v[i - 1] in ('--fl', '--fr', '--rl', '--rr', '--at') else v[i] for i in range(len(v))]
    a = a.parse_args([k for k in v if k is not None])
    look(a) if a.do == 'look' else fit(a)


if __name__ == '__main__':
    main()
