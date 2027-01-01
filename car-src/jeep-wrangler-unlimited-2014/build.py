"""Builds the exterior, wheels, axles outline and interior silhouette of the 2014 Jeep Wrangler Unlimited (JK).

No scan yet: proportions follow published dimensions (see README.md) and online photos.
Pure Python 3 standard library — no Blender or extra packages required.

Run from the repo's folder:
    python3 car-src/jeep-wrangler-unlimited-2014/build.py /tmp/jeep-out
Then put both GLB files into the app:
    node scripts/put-model.mjs jeep-wrangler-unlimited-2014 base /tmp/jeep-out/base.glb
    node scripts/put-model.mjs jeep-wrangler-unlimited-2014 body /tmp/jeep-out/body.glb

Coordinates match the app: 1 unit = 10 cm, [x: car's left, y: up, z: forward],
origin at the middle of the front axle on the ground.
"""
import json
import math
import os
import struct
import sys

# Published dimensions in app units (1 unit = 10 cm)
WHEELBASE = 29.46       # 116.0 in (294.6 cm)
WIDTH = 18.72           # 73.7 in (187.2 cm) without mirrors, flare to flare
HEIGHT = 18.00          # 70.9 in (180.0 cm) hardtop
TRACK_HALF = 7.86       # 61.9 in (157.2 cm) / 2
TUB_HALF = 7.75         # JK steel tub half-width (~155 cm)
FLARE_OUT = WIDTH / 2   # 9.36 outer edge of fender flares

# Tires: 255/75R17 (standard on Rubicon / Sport S / Freedom; Sahara uses 255/70R18, same OD)
TIRE_R = 4.00           # carcass radius; +0.075 lug height -> 4.075 outer radius (81.5 cm OD)
TIRE_LUG = 0.075
TIRE_Y = TIRE_R + TIRE_LUG
TIRE_W = 2.55           # 25.5 cm width
RIM_R = 2.16            # 17 in rim diameter (43.2 cm) / 2

# Longitudinal coordinates (z forward from front axle)
FRONT_BUMPER_Z = 6.60   # short JK front overhang
GRILLE_Z = 4.42         # flat JK 7-slot grille face
REAR_AXLE_Z = -WHEELBASE
TUB_REAR_Z = -35.60
REAR_BUMPER_Z = -37.44  # bumper-to-bumper: 6.60 + 37.44 = 44.04 (173.4 in)
SPARE_Z = -38.96        # back of spare: -38.96 - 1.275 = -40.24 -> total 46.84 (184.4 in)

# Vertical anchors
SILL_Y = 4.45
BELT_Y = 11.45
HOOD_COWL_Y = 11.75
ARCH_TOP_Y = 9.95
ROOF_Y = HEIGHT


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def mat(name, rgb, metallic=0.0, roughness=0.5, alpha=1.0, emissive=None):
    m = {
        'name': name,
        'pbrMetallicRoughness': {
            'baseColorFactor': [round(srgb_to_lin(c), 5) for c in rgb] + [alpha],
            'metallicFactor': metallic,
            'roughnessFactor': roughness,
        },
    }
    if alpha < 1.0:
        m['alphaMode'] = 'BLEND'
    if emissive:
        m['emissiveFactor'] = [round(srgb_to_lin(c), 5) for c in emissive]
    return m


# Jeep Anvil Clear Coat (paint code PDS / LDS): non-metallic slate blue-gray
MATERIALS = [
    mat('anvil_gray', (0.37, 0.425, 0.46), metallic=0.08, roughness=0.33),
    mat('hardtop_black', (0.11, 0.115, 0.12), metallic=0.02, roughness=0.78),
    mat('trim_black', (0.10, 0.105, 0.11), metallic=0.04, roughness=0.70),
    mat('tire_rubber', (0.085, 0.088, 0.092), metallic=0.0, roughness=0.88),
    mat('alloy_silver', (0.76, 0.78, 0.80), metallic=0.80, roughness=0.26),
    mat('chrome', (0.88, 0.90, 0.92), metallic=0.95, roughness=0.14),
    mat('steel_dark', (0.14, 0.145, 0.155), metallic=0.50, roughness=0.52),
    mat('rotor_steel', (0.56, 0.57, 0.59), metallic=0.85, roughness=0.36),
    mat('caliper_gray', (0.30, 0.31, 0.33), metallic=0.45, roughness=0.48),
    mat('glass_front', (0.10, 0.14, 0.16), metallic=0.15, roughness=0.08, alpha=0.54),
    mat('glass_tint', (0.06, 0.08, 0.10), metallic=0.15, roughness=0.08, alpha=0.80),
    mat('headlight_lens', (0.95, 0.95, 0.90), metallic=0.10, roughness=0.10, emissive=(0.35, 0.35, 0.30)),
    mat('amber', (0.94, 0.46, 0.05), metallic=0.05, roughness=0.24, emissive=(0.18, 0.07, 0.0)),
    mat('taillight_red', (0.72, 0.05, 0.05), metallic=0.05, roughness=0.22, emissive=(0.15, 0.01, 0.01)),
    mat('reverse_white', (0.88, 0.89, 0.90), metallic=0.05, roughness=0.22),
    mat('interior_dark', (0.13, 0.135, 0.145), metallic=0.0, roughness=0.85),
    mat('interior_seat', (0.18, 0.185, 0.195), metallic=0.0, roughness=0.88),
    mat('radiator_dark', (0.05, 0.052, 0.056), metallic=0.25, roughness=0.75),
    mat('silver_badge', (0.80, 0.82, 0.84), metallic=0.82, roughness=0.24),
    mat('hook_red', (0.58, 0.09, 0.08), metallic=0.20, roughness=0.45),
]
MAT_IDX = {m['name']: i for i, m in enumerate(MATERIALS)}


# ---------------------------------------------------------------- geometry helpers
def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vcross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vnorm(a):
    length = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / length, a[1] / length, a[2] / length) if length > 1e-9 else (0.0, 1.0, 0.0)


def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.prims = {}  # mat_idx -> {'pos': [], 'nor': [], 'idx': []}

    def _p(self, mname):
        mi = MAT_IDX[mname]
        if mi not in self.prims:
            self.prims[mi] = {'pos': [], 'nor': [], 'idx': []}
        return self.prims[mi]

    def tri(self, mname, a, b, c, na=None, nb=None, nc=None):
        p = self._p(mname)
        n = vnorm(vcross(vsub(b, a), vsub(c, a)))
        base = len(p['pos']) // 3
        for pt, nn in ((a, na or n), (b, nb or n), (c, nc or n)):
            p['pos'].extend(pt)
            p['nor'].extend(vnorm(nn))
        p['idx'].extend((base, base + 1, base + 2))

    def quad(self, mname, a, b, c, d, na=None, nb=None, nc=None, nd=None):
        if na is None:
            self.tri(mname, a, b, c)
            self.tri(mname, a, c, d)
        else:
            self.tri(mname, a, b, c, na, nb, nc)
            self.tri(mname, a, c, d, na, nc, nd)

    def box(self, mname, x0, y0, z0, x1, y1, z1, bevel=0.0):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if z0 > z1:
            z0, z1 = z1, z0
        b = min(bevel, (x1 - x0) * 0.4, (y1 - y0) * 0.4, (z1 - z0) * 0.4)
        if b <= 1e-4:
            p000, p100 = (x0, y0, z0), (x1, y0, z0)
            p010, p110 = (x0, y1, z0), (x1, y1, z0)
            p001, p101 = (x0, y0, z1), (x1, y0, z1)
            p011, p111 = (x0, y1, z1), (x1, y1, z1)
            self.quad(mname, p101, p100, p110, p111)  # +x
            self.quad(mname, p000, p001, p011, p010)  # -x
            self.quad(mname, p011, p111, p110, p010)  # +y
            self.quad(mname, p000, p100, p101, p001)  # -y
            self.quad(mname, p001, p101, p111, p011)  # +z
            self.quad(mname, p100, p000, p010, p110)  # -z
            return
        # Octagonal prism with chamfered edges on all 3 axes via inset box + faces
        ix0, ix1 = x0 + b, x1 - b
        iy0, iy1 = y0 + b, y1 - b
        iz0, iz1 = z0 + b, z1 - b
        # 6 main flat faces
        self.quad(mname, (x1, iy0, iz1), (x1, iy0, iz0), (x1, iy1, iz0), (x1, iy1, iz1))
        self.quad(mname, (x0, iy0, iz0), (x0, iy0, iz1), (x0, iy1, iz1), (x0, iy1, iz0))
        self.quad(mname, (ix0, y1, iz1), (ix1, y1, iz1), (ix1, y1, iz0), (ix0, y1, iz0))
        self.quad(mname, (ix0, y0, iz0), (ix1, y0, iz0), (ix1, y0, iz1), (ix0, y0, iz1))
        self.quad(mname, (ix0, iy0, z1), (ix1, iy0, z1), (ix1, iy1, z1), (ix0, iy1, z1))
        self.quad(mname, (ix1, iy0, z0), (ix0, iy0, z0), (ix0, iy1, z0), (ix1, iy1, z0))
        # 12 chamfer strips
        self.quad(mname, (ix1, y1, iz1), (x1, iy1, iz1), (x1, iy1, iz0), (ix1, y1, iz0))
        self.quad(mname, (x0, iy1, iz1), (ix0, y1, iz1), (ix0, y1, iz0), (x0, iy1, iz0))
        self.quad(mname, (x1, iy0, iz1), (ix1, y0, iz1), (ix1, y0, iz0), (x1, iy0, iz0))
        self.quad(mname, (ix0, y0, iz1), (x0, iy0, iz1), (x0, iy0, iz0), (ix0, y0, iz0))
        self.quad(mname, (ix1, iy0, z1), (x1, iy0, iz1), (x1, iy1, iz1), (ix1, iy1, z1))
        self.quad(mname, (x0, iy0, iz1), (ix0, iy0, z1), (ix0, iy1, z1), (x0, iy1, iz1))
        self.quad(mname, (x1, iy0, iz0), (ix1, iy0, z0), (ix1, iy1, z0), (x1, iy1, iz0))
        self.quad(mname, (ix0, iy0, z0), (x0, iy0, iz0), (x0, iy1, iz0), (ix0, iy1, z0))
        self.quad(mname, (ix0, iy1, z1), (ix1, iy1, z1), (ix1, y1, iz1), (ix0, y1, iz1))
        self.quad(mname, (ix0, y0, iz1), (ix1, y0, iz1), (ix1, iy0, z1), (ix0, iy0, z1))
        self.quad(mname, (ix0, y1, iz0), (ix1, y1, iz0), (ix1, iy1, z0), (ix0, iy1, z0))
        self.quad(mname, (ix0, iy0, z0), (ix1, iy0, z0), (ix1, y0, iz0), (ix0, y0, iz0))
        # 8 corner triangles
        self.tri(mname, (x1, iy1, iz1), (ix1, y1, iz1), (ix1, iy1, z1))
        self.tri(mname, (ix0, y1, iz1), (x0, iy1, iz1), (ix0, iy1, z1))
        self.tri(mname, (ix1, y0, iz1), (x1, iy0, iz1), (ix1, iy0, z1))
        self.tri(mname, (x0, iy0, iz1), (ix0, y0, iz1), (ix0, iy0, z1))
        self.tri(mname, (ix1, y1, iz0), (x1, iy1, iz0), (ix1, iy1, z0))
        self.tri(mname, (x0, iy1, iz0), (ix0, y1, iz0), (ix0, iy1, z0))
        self.tri(mname, (x1, iy0, iz0), (ix1, iy0, iz0), (ix1, iy0, z0))
        self.tri(mname, (ix0, y0, iz0), (x0, iy0, iz0), (ix0, iy0, z0))

    def hex_solid(self, mname, pts):
        """pts: 8 corners [b0,b1,b2,b3, t0,t1,t2,t3] where b0..b3 CCW seen from top (+y)."""
        b0, b1, b2, b3, t0, t1, t2, t3 = pts
        cx = sum(p[0] for p in pts) / 8.0
        cy = sum(p[1] for p in pts) / 8.0
        cz = sum(p[2] for p in pts) / 8.0
        ctr = (cx, cy, cz)
        for a, b, c, d in (
            (b0, b3, b2, b1),
            (t0, t1, t2, t3),
            (b0, b1, t1, t0),
            (b1, b2, t2, t1),
            (b2, b3, t3, t2),
            (b3, b0, t0, t3),
        ):
            n = vcross(vsub(b, a), vsub(c, a))
            fc = ((a[0] + b[0] + c[0] + d[0]) / 4, (a[1] + b[1] + c[1] + d[1]) / 4, (a[2] + b[2] + c[2] + d[2]) / 4)
            if vdot(n, vsub(fc, ctr)) < 0:
                self.quad(mname, a, d, c, b)
            else:
                self.quad(mname, a, b, c, d)

    def prism_z(self, mname, poly_xy, z0, z1, cap0=True, cap1=True):
        """Extrude a 2D polygon [(x,y), ...] along z from z0 to z1."""
        if z0 > z1:
            z0, z1 = z1, z0
        # Ensure CCW in XY plane
        area = sum(poly_xy[i][0] * poly_xy[(i + 1) % len(poly_xy)][1] - poly_xy[(i + 1) % len(poly_xy)][0] * poly_xy[i][1] for i in range(len(poly_xy)))
        if area < 0:
            poly_xy = list(reversed(poly_xy))
        n = len(poly_xy)
        for i in range(n):
            x0, y0 = poly_xy[i]
            x1, y1 = poly_xy[(i + 1) % n]
            self.quad(mname, (x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1))
        if cap1:
            # Fan triangulation (works for convex & star-shaped polygons)
            cx = sum(p[0] for p in poly_xy) / n
            cy = sum(p[1] for p in poly_xy) / n
            for i in range(n):
                x0, y0 = poly_xy[i]
                x1, y1 = poly_xy[(i + 1) % n]
                self.tri(mname, (cx, cy, z1), (x0, y0, z1), (x1, y1, z1))
        if cap0:
            cx = sum(p[0] for p in poly_xy) / n
            cy = sum(p[1] for p in poly_xy) / n
            for i in range(n):
                x0, y0 = poly_xy[i]
                x1, y1 = poly_xy[(i + 1) % n]
                self.tri(mname, (cx, cy, z0), (x1, y1, z0), (x0, y0, z0))

    def prism_x(self, mname, poly_zy, x0, x1, cap0=True, cap1=True):
        """Extrude a 2D polygon [(z,y), ...] along x from x0 to x1."""
        if x0 > x1:
            x0, x1 = x1, x0
        area = sum(poly_zy[i][0] * poly_zy[(i + 1) % len(poly_zy)][1] - poly_zy[(i + 1) % len(poly_zy)][0] * poly_zy[i][1] for i in range(len(poly_zy)))
        if area < 0:
            poly_zy = list(reversed(poly_zy))
        n = len(poly_zy)
        for i in range(n):
            z0, y0 = poly_zy[i]
            z1, y1 = poly_zy[(i + 1) % n]
            self.quad(mname, (x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0))
        if cap1:
            cz = sum(p[0] for p in poly_zy) / n
            cy = sum(p[1] for p in poly_zy) / n
            for i in range(n):
                z0, y0 = poly_zy[i]
                z1, y1 = poly_zy[(i + 1) % n]
                self.tri(mname, (x1, cy, cz), (x1, y1, z1), (x1, y0, z0))
        if cap0:
            cz = sum(p[0] for p in poly_zy) / n
            cy = sum(p[1] for p in poly_zy) / n
            for i in range(n):
                z0, y0 = poly_zy[i]
                z1, y1 = poly_zy[(i + 1) % n]
                self.tri(mname, (x0, cy, cz), (x0, y0, z0), (x0, y1, z1))

    def cylinder(self, mname, p0, p1, r0, r1=None, segs=24, cap0=True, cap1=True, smooth=True):
        if r1 is None:
            r1 = r0
        axis = vsub(p1, p0)
        length = math.sqrt(vdot(axis, axis))
        if length < 1e-6:
            return
        ez = vnorm(axis)
        ref = (0.0, 1.0, 0.0) if abs(ez[1]) < 0.9 else (1.0, 0.0, 0.0)
        ex = vnorm(vcross(ref, ez))
        ey = vnorm(vcross(ez, ex))
        ring0, ring1, nrms = [], [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            d = (ex[0] * ca + ey[0] * sa, ex[1] * ca + ey[1] * sa, ex[2] * ca + ey[2] * sa)
            nrms.append(d)
            ring0.append((p0[0] + d[0] * r0, p0[1] + d[1] * r0, p0[2] + d[2] * r0))
            ring1.append((p1[0] + d[0] * r1, p1[1] + d[1] * r1, p1[2] + d[2] * r1))
        for i in range(segs):
            j = (i + 1) % segs
            if smooth:
                self.quad(mname, ring0[i], ring0[j], ring1[j], ring1[i], nrms[i], nrms[j], nrms[j], nrms[i])
            else:
                self.quad(mname, ring0[i], ring0[j], ring1[j], ring1[i])
        if cap0:
            neg = (-ez[0], -ez[1], -ez[2])
            for i in range(segs):
                j = (i + 1) % segs
                self.tri(mname, p0, ring0[j], ring0[i], neg, neg, neg)
        if cap1:
            for i in range(segs):
                j = (i + 1) % segs
                self.tri(mname, p1, ring1[i], ring1[j], ez, ez, ez)

    def lathe(self, mname, center, axis_vec, profile, segs=36):
        """Revolve a closed/open profile [(axial_offset, radius), ...] around axis_vec through center."""
        ez = vnorm(axis_vec)
        ref = (0.0, 1.0, 0.0) if abs(ez[1]) < 0.9 else (1.0, 0.0, 0.0)
        ex = vnorm(vcross(ref, ez))
        ey = vnorm(vcross(ez, ex))
        rings = []
        for ax, rad in profile:
            ring = []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                ca, sa = math.cos(a), math.sin(a)
                d = (ex[0] * ca + ey[0] * sa, ex[1] * ca + ey[1] * sa, ex[2] * ca + ey[2] * sa)
                pt = (center[0] + ez[0] * ax + d[0] * rad,
                      center[1] + ez[1] * ax + d[1] * rad,
                      center[2] + ez[2] * ax + d[2] * rad)
                ring.append((pt, d))
            rings.append(ring)
        for k in range(len(rings) - 1):
            ax0, r0 = profile[k]
            ax1, r1 = profile[k + 1]
            # Outward normal in profile plane: (d_ax, d_rad) -> (d_rad, -d_ax) rotated
            da = ax1 - ax0
            dr = r1 - r0
            seg_len = math.hypot(da, dr)
            if seg_len < 1e-6:
                continue
            nr = da / seg_len
            na = -dr / seg_len
            for i in range(segs):
                j = (i + 1) % segs
                p00, d0 = rings[k][i]
                p01, d1 = rings[k][j]
                p11, _ = rings[k + 1][j]
                p10, _ = rings[k + 1][i]
                n0 = (d0[0] * nr + ez[0] * na, d0[1] * nr + ez[1] * na, d0[2] * nr + ez[2] * na)
                n1 = (d1[0] * nr + ez[0] * na, d1[1] * nr + ez[1] * na, d1[2] * nr + ez[2] * na)
                # Ensure outward winding relative to center
                self.quad(mname, p00, p01, p11, p10, n0, n1, n1, n0)

    def mirrored_copy(self, name):
        """Mirror across x = 0 plane and flip triangle winding."""
        out = MeshBuilder(name)
        for mi, src in self.prims.items():
            pos = []
            nor = []
            for i in range(0, len(src['pos']), 3):
                pos.extend((-src['pos'][i], src['pos'][i + 1], src['pos'][i + 2]))
                nor.extend((-src['nor'][i], src['nor'][i + 1], src['nor'][i + 2]))
            idx = []
            for i in range(0, len(src['idx']), 3):
                idx.extend((src['idx'][i], src['idx'][i + 2], src['idx'][i + 1]))
            out.prims[mi] = {'pos': pos, 'nor': nor, 'idx': idx}
        return out


# ---------------------------------------------------------------- reusable builders
def build_tire_and_rim(tire_name, rim_name, cx, cy, cz, axis='x', outward=1):
    """Build a chunky 255/75R17 AT tire and 5-spoke JK silver alloy wheel."""
    tire = MeshBuilder(tire_name)
    rim = MeshBuilder(rim_name)
    hw = TIRE_W / 2
    # Axis vector pointing outward from vehicle center
    av = (float(outward), 0.0, 0.0) if axis == 'x' else (0.0, 0.0, float(outward))
    ctr = (cx, cy, cz)

    # Rounded AT tire profile (axial_offset, radius) — closed loop CCW so normals point out
    R, RR = TIRE_R, RIM_R
    prof = [
        (-hw * 0.78, RR - 0.05),
        (-hw * 0.96, RR + 0.48),
        (-hw, RR + 1.05),
        (-hw * 0.96, R - 0.34),
        (-hw * 0.80, R - 0.04),
        (-hw * 0.72, R),
        (hw * 0.72, R),
        (hw * 0.80, R - 0.04),
        (hw * 0.96, R - 0.34),
        (hw, RR + 1.05),
        (hw * 0.96, RR + 0.48),
        (hw * 0.78, RR - 0.05),
        (-hw * 0.78, RR - 0.05),
    ]
    tire.lathe('tire_rubber', ctr, av, prof, segs=36)

    # All-terrain shoulder tread blocks (28 lugs per side for crisp Wrangler silhouette)
    n_lugs = 28
    ez = vnorm(av)
    ref = (0.0, 1.0, 0.0)
    ex = vnorm(vcross(ref, ez))
    ey = vnorm(vcross(ez, ex))
    for i in range(n_lugs):
        a = 2.0 * math.pi * i / n_lugs
        ca, sa = math.cos(a), math.sin(a)
        rad = (ex[0] * ca + ey[0] * sa, ex[1] * ca + ey[1] * sa, ex[2] * ca + ey[2] * sa)
        tan = (-ex[0] * sa + ey[0] * ca, -ex[1] * sa + ey[1] * ca, -ex[2] * sa + ey[2] * ca)
        for sgn in (-1.0, 1.0):
            ax0 = sgn * hw * 0.25 if (i % 2 == 0) else sgn * hw * 0.12
            ax1 = sgn * hw * 0.88
            if ax0 > ax1:
                ax0, ax1 = ax1, ax0
            w_t = 0.24
            r0, r1 = R - 0.06, R + 0.075
            pts = []
            for rr in (r0, r1):
                for tt in (-w_t, w_t):
                    for axv in (ax0, ax1):
                        pts.append((
                            cx + ez[0] * axv + rad[0] * rr + tan[0] * tt,
                            cy + ez[1] * axv + rad[1] * rr + tan[1] * tt,
                            cz + ez[2] * axv + rad[2] * rr + tan[2] * tt,
                        ))
            # reorder to [b0,b1,b2,b3, t0,t1,t2,t3]
            tire.hex_solid('tire_rubber', [pts[0], pts[1], pts[3], pts[2], pts[4], pts[5], pts[7], pts[6]])

    # Rim outer barrel + lip
    rim_prof = [
        (-hw * 0.72, RR - 0.18),
        (hw * 0.76, RR - 0.18),
        (hw * 0.82, RR + 0.06),
        (hw * 0.78, RR + 0.10),
        (hw * 0.62, RR - 0.04),
        (-hw * 0.72, RR - 0.04),
        (-hw * 0.72, RR - 0.18),
    ]
    rim.lathe('alloy_silver', ctr, av, rim_prof, segs=30)

    # Dark inner wheel barrel backing (so you can't see through to the opposite wheel)
    p_back0 = vadd(ctr, (ez[0] * hw * 0.18, ez[1] * hw * 0.18, ez[2] * hw * 0.18))
    p_back1 = vadd(ctr, (ez[0] * hw * 0.24, ez[1] * hw * 0.24, ez[2] * hw * 0.24))
    rim.cylinder('steel_dark', p_back0, p_back1, RR - 0.17, RR - 0.17, segs=24, smooth=True)

    # Center hub + chrome cap
    p_hub0 = vadd(ctr, (ez[0] * hw * 0.22, ez[1] * hw * 0.22, ez[2] * hw * 0.22))
    p_hub1 = vadd(ctr, (ez[0] * hw * 0.68, ez[1] * hw * 0.68, ez[2] * hw * 0.68))
    rim.cylinder('alloy_silver', p_hub0, p_hub1, 0.92, 0.72, segs=20, smooth=True)
    p_cap1 = vadd(ctr, (ez[0] * hw * 0.74, ez[1] * hw * 0.74, ez[2] * hw * 0.74))
    rim.cylinder('chrome', p_hub1, p_cap1, 0.42, 0.36, segs=18, smooth=True)

    # 5 classic JK wide alloy spokes + 5 chrome lug nuts
    for i in range(5):
        a = 2.0 * math.pi * i / 5.0 + 0.18
        ca, sa = math.cos(a), math.sin(a)
        rad = (ex[0] * ca + ey[0] * sa, ex[1] * ca + ey[1] * sa, ex[2] * ca + ey[2] * sa)
        tan = (-ex[0] * sa + ey[0] * ca, -ex[1] * sa + ey[1] * ca, -ex[2] * sa + ey[2] * ca)
        # Wide sculpted spoke tapering slightly toward rim
        pts = []
        for rr, wt, ax_out in ((0.70, 0.36, hw * 0.66), (RR - 0.08, 0.27, hw * 0.73)):
            for ax_in in (hw * 0.42, ax_out):
                for s_t in (-wt, wt):
                    pts.append((
                        cx + ez[0] * ax_in + rad[0] * rr + tan[0] * s_t,
                        cy + ez[1] * ax_in + rad[1] * rr + tan[1] * s_t,
                        cz + ez[2] * ax_in + rad[2] * rr + tan[2] * s_t,
                    ))
        rim.hex_solid('alloy_silver', [pts[0], pts[1], pts[3], pts[2], pts[4], pts[5], pts[7], pts[6]])

        # Chrome lug nut (5x5" bolt circle, r = 0.635 units = 6.35 cm radius)
        al = a + math.pi / 5.0
        cl, sl = math.cos(al), math.sin(al)
        lr = (ex[0] * cl + ey[0] * sl, ex[1] * cl + ey[1] * sl, ex[2] * cl + ey[2] * sl)
        lp0 = (cx + ez[0] * hw * 0.56 + lr[0] * 0.56, cy + ez[1] * hw * 0.56 + lr[1] * 0.56, cz + ez[2] * hw * 0.56 + lr[2] * 0.56)
        lp1 = (cx + ez[0] * hw * 0.76 + lr[0] * 0.56, cy + ez[1] * hw * 0.76 + lr[1] * 0.56, cz + ez[2] * hw * 0.76 + lr[2] * 0.56)
        rim.cylinder('chrome', lp0, lp1, 0.11, 0.10, segs=6, smooth=False)

    return tire, rim


def build_brake(name, cx, cy, cz):
    b = MeshBuilder(name)
    # 11.9 in (~30.2 cm) rotor disc behind wheel spokes
    b.cylinder('rotor_steel', (cx - 0.55, cy, cz), (cx - 0.30, cy, cz), 1.51, 1.51, segs=24, smooth=True)
    b.cylinder('steel_dark', (cx - 0.30, cy, cz), (cx - 0.10, cy, cz), 0.78, 0.78, segs=18, smooth=True)
    # Caliper silhouette on upper rear side of rotor
    b.box('caliper_gray', cx - 0.68, cy + 0.15, cz - 1.62, cx - 0.14, cy + 1.15, cz - 0.72, bevel=0.06)
    return b


def build_underbody():
    u = MeshBuilder('underbody')
    # Ladder frame rails (left and right)
    for sgn in (-1.0, 1.0):
        u.box('steel_dark', sgn * 3.85 - 0.45, 3.85, -36.5, sgn * 3.85 + 0.45, 5.15, 5.4, bevel=0.05)
    # Crossmembers
    for zc in (5.0, 0.0, -9.5, -18.5, -29.5, -35.8):
        u.box('steel_dark', -3.9, 3.95, zc - 0.38, 3.9, 4.95, zc + 0.38)
    # Front solid axle (Dana 30) & differential pumpkin (driver side offset on JK!)
    u.cylinder('steel_dark', (-6.9, TIRE_Y, 0.0), (6.9, TIRE_Y, 0.0), 0.36, 0.36, segs=14)
    u.cylinder('steel_dark', (2.3, TIRE_Y, -0.7), (2.3, TIRE_Y, 0.85), 1.05, 0.90, segs=14)
    # Rear solid axle (Dana 44) & center differential
    u.cylinder('steel_dark', (-6.9, TIRE_Y, REAR_AXLE_Z), (6.9, TIRE_Y, REAR_AXLE_Z), 0.40, 0.40, segs=14)
    u.cylinder('steel_dark', (0.0, TIRE_Y, REAR_AXLE_Z - 0.85), (0.0, TIRE_Y, REAR_AXLE_Z + 0.85), 1.18, 1.02, segs=14)
    # Front & rear coil springs silhouette
    for zc in (0.0, REAR_AXLE_Z):
        for sgn in (-1.0, 1.0):
            u.cylinder('steel_dark', (sgn * 5.2, TIRE_Y + 0.3, zc), (sgn * 5.2, 6.2, zc), 0.50, 0.50, segs=10)
    # Skid plate / fuel tank / transfer case silhouette
    u.box('steel_dark', -3.3, 3.55, -25.5, 3.3, 4.85, -7.5, bevel=0.10)
    # Driveshafts
    u.cylinder('steel_dark', (0.0, 4.35, -13.0), (0.0, TIRE_Y, REAR_AXLE_Z + 0.7), 0.28, 0.28, segs=10)
    u.cylinder('steel_dark', (1.1, 4.10, -10.5), (2.3, TIRE_Y, -0.6), 0.24, 0.24, segs=10)
    # Rear muffler & tailpipe tip (exits on rear left/driver side)
    u.box('steel_dark', -3.2, 3.65, -35.0, 3.2, 4.75, -31.8, bevel=0.12)
    u.cylinder('steel_dark', (3.0, 4.05, -34.2), (4.8, 3.85, -36.5), 0.24, 0.24, segs=10)
    return u


def build_interior():
    it = MeshBuilder('interior')
    # Floor pan & lower tub interior (keeps dark solid volume behind glass & wheel wells)
    it.box('interior_dark', -7.25, 4.65, -34.8, 7.25, 6.3, -6.2)
    # Firewall / engine bay dark block so wheel wells never see through the front
    it.box('interior_dark', -6.25, 4.8, -6.2, 6.25, 10.65, 3.9)
    # Dashboard & steering column (LHD -> driver on +x)
    it.box('interior_dark', -7.1, 7.8, -8.8, 7.1, 11.4, -6.2, bevel=0.12)
    it.cylinder('interior_dark', (3.85, 9.8, -8.6), (3.85, 10.4, -10.4), 0.26, 0.22, segs=12)
    # Steering wheel ring
    for i in range(16):
        a0 = 2.0 * math.pi * i / 16
        a1 = 2.0 * math.pi * (i + 1) / 16
        r = 1.65
        p0 = (3.85 + math.cos(a0) * r, 10.55 + math.sin(a0) * r * 0.92, -10.5 + math.sin(a0) * 0.35)
        p1 = (3.85 + math.cos(a1) * r, 10.55 + math.sin(a1) * r * 0.92, -10.5 + math.sin(a1) * 0.35)
        it.cylinder('interior_dark', p0, p1, 0.14, 0.14, segs=6)
    # Front bucket seats (+x driver, -x passenger)
    for sx in (-3.6, 3.6):
        it.box('interior_seat', sx - 2.2, 6.2, -15.6, sx + 2.2, 7.8, -11.4, bevel=0.18)
        it.box('interior_seat', sx - 2.1, 7.6, -16.8, sx + 2.1, 13.0, -15.0, bevel=0.18)
        it.box('interior_seat', sx - 1.0, 13.1, -16.5, sx + 1.0, 14.5, -15.5, bevel=0.15)
    # Rear 60/40 bench seat
    it.box('interior_seat', -6.0, 6.3, -25.4, 6.0, 7.9, -21.2, bevel=0.18)
    it.box('interior_seat', -5.9, 7.8, -26.5, 5.9, 12.8, -24.8, bevel=0.18)
    for sx in (-3.8, 0.0, 3.8):
        it.box('interior_seat', sx - 0.9, 12.8, -26.3, sx + 0.9, 14.1, -25.3, bevel=0.12)
    # Iconic JK padded sport/roll bar visible through glass!
    it.cylinder('interior_dark', (6.5, 11.4, -15.9), (6.5, 16.9, -15.9), 0.38, 0.38, segs=10)
    it.cylinder('interior_dark', (-6.5, 11.4, -15.9), (-6.5, 16.9, -15.9), 0.38, 0.38, segs=10)
    it.cylinder('interior_dark', (-6.5, 16.9, -15.9), (6.5, 16.9, -15.9), 0.42, 0.42, segs=10)
    for sgn in (-1.0, 1.0):
        it.cylinder('interior_dark', (sgn * 6.5, 16.9, -15.9), (sgn * 6.5, 16.8, -29.0), 0.36, 0.36, segs=10)
        it.cylinder('interior_dark', (sgn * 6.5, 16.8, -29.0), (sgn * 6.5, 10.0, -34.2), 0.36, 0.36, segs=10)
    # Inner dark wheel well liners (tucked cleanly behind grille and under fender flares)
    for sgn in (-1.0, 1.0):
        fx0, fx1 = (5.05, 6.20) if sgn > 0 else (-6.20, -5.05)
        it.box('radiator_dark', fx0, 4.70, -4.75, fx1, 9.15, 3.80)
        rx0, rx1 = (5.40, 7.25) if sgn > 0 else (-7.25, -5.40)
        it.box('radiator_dark', rx0, 4.70, REAR_AXLE_Z - 4.45, rx1, 9.25, REAR_AXLE_Z + 4.45)
    return it


# ---------------------------------------------------------------- body builders
def build_body_tub():
    b = MeshBuilder('body_tub')
    # Side rocker/lower body tub between front and rear arches (z = -4.9 to -24.6)
    b.box('anvil_gray', -TUB_HALF, SILL_Y, -24.6, TUB_HALF, BELT_Y, -4.9, bevel=0.14)
    # Rear quarter panels behind rear arch (z = -35.6 to -34.0) + above rear arch
    b.box('anvil_gray', -TUB_HALF, SILL_Y, TUB_REAR_Z, TUB_HALF, BELT_Y, -33.7, bevel=0.16)
    b.box('anvil_gray', -TUB_HALF, ARCH_TOP_Y - 0.35, -34.6, TUB_HALF, BELT_Y, -24.2, bevel=0.12)
    # Subtle rear corner wrap above bumper
    for sgn in (-1.0, 1.0):
        x0, x1 = (TUB_HALF - 0.8, TUB_HALF + 0.02) if sgn > 0 else (-TUB_HALF - 0.02, -TUB_HALF + 0.8)
        b.box('anvil_gray', x0, SILL_Y + 0.1, TUB_REAR_Z - 0.02, x1, BELT_Y, -34.2, bevel=0.10)
    # Front quarter panel sides ahead of front door & above front flare
    b.box('anvil_gray', -TUB_HALF, ARCH_TOP_Y - 0.35, -5.6, TUB_HALF, BELT_Y - 0.04, -2.5, bevel=0.12)
    # Tapered front fender side cheeks meeting the narrower JK grille flush under the hood
    for sgn in (-1.0, 1.0):
        if sgn > 0:
            pts = [
                (6.22, ARCH_TOP_Y - 0.35, 4.35), (TUB_HALF, ARCH_TOP_Y - 0.35, -2.65),
                (5.40, ARCH_TOP_Y - 0.35, -2.65), (5.40, ARCH_TOP_Y - 0.35, 4.35),
                (6.22, BELT_Y - 0.04, 4.35), (TUB_HALF, BELT_Y - 0.04, -2.65),
                (5.40, BELT_Y - 0.04, -2.65), (5.40, BELT_Y - 0.04, 4.35),
            ]
        else:
            pts = [
                (-TUB_HALF, ARCH_TOP_Y - 0.35, -2.65), (-6.22, ARCH_TOP_Y - 0.35, 4.35),
                (-5.40, ARCH_TOP_Y - 0.35, 4.35), (-5.40, ARCH_TOP_Y - 0.35, -2.65),
                (-TUB_HALF, BELT_Y - 0.04, -2.65), (-6.22, BELT_Y - 0.04, 4.35),
                (-5.40, BELT_Y - 0.04, 4.35), (-5.40, BELT_Y - 0.04, -2.65),
            ]
        b.hex_solid('anvil_gray', pts)
    # Black fuel filler door recess on left (driver) rear quarter panel
    b.cylinder('trim_black', (TUB_HALF - 0.04, 9.65, -34.25), (TUB_HALF + 0.12, 9.65, -34.25), 0.72, 0.70, segs=20)
    b.cylinder('radiator_dark', (TUB_HALF + 0.06, 9.65, -34.25), (TUB_HALF + 0.14, 9.65, -34.25), 0.56, 0.56, segs=20)
    # Rocker black body-side pinch seam trim underneath sills
    for sgn in (-1.0, 1.0):
        b.box('trim_black', sgn * TUB_HALF - 0.18, SILL_Y - 0.35, -24.5, sgn * TUB_HALF + 0.18, SILL_Y + 0.08, -5.0)
    # Side "WRANGLER" / Trail Rated badge accents placed cleanly ahead of the door hinge seam
    for sgn in (-1.0, 1.0):
        x0, x1 = (TUB_HALF - 0.01, TUB_HALF + 0.08) if sgn > 0 else (-TUB_HALF - 0.08, -TUB_HALF + 0.01)
        b.cylinder('silver_badge', (x0, 10.72, -3.95), (x1, 10.72, -3.95), 0.25, 0.25, segs=16)
        b.box('silver_badge', x0, 10.12, -5.45, x1, 10.28, -4.15)
    return b


def build_hood():
    h = MeshBuilder('hood')
    # Tapered flat JK hood spanning from grille (+4.35) to cowl (-5.85)
    pts = [
        (-6.22, BELT_Y - 0.10, 4.35), (6.22, BELT_Y - 0.10, 4.35),
        (7.72, BELT_Y - 0.10, -5.85), (-7.72, BELT_Y - 0.10, -5.85),
        (-5.96, BELT_Y + 0.22, 4.18), (5.96, BELT_Y + 0.22, 4.18),
        (7.48, HOOD_COWL_Y, -5.85), (-7.48, HOOD_COWL_Y, -5.85),
    ]
    h.hex_solid('anvil_gray', pts)
    # Iconic raised JK central power bulge
    bpts = [
        (-3.20, BELT_Y + 0.16, 3.65), (3.20, BELT_Y + 0.16, 3.65),
        (4.15, HOOD_COWL_Y - 0.05, -5.45), (-4.15, HOOD_COWL_Y - 0.05, -5.45),
        (-2.55, BELT_Y + 0.56, 3.10), (2.55, BELT_Y + 0.56, 3.10),
        (3.45, HOOD_COWL_Y + 0.34, -5.30), (-3.45, HOOD_COWL_Y + 0.34, -5.30),
    ]
    h.hex_solid('anvil_gray', bpts)
    # Black windshield bumper rest pads + washer nozzle
    for sgn in (-1.0, 1.0):
        h.box('trim_black', sgn * 2.15 - 0.16, HOOD_COWL_Y + 0.22, -2.55, sgn * 2.15 + 0.16, HOOD_COWL_Y + 0.44, -1.65, bevel=0.04)
    h.box('trim_black', -0.22, HOOD_COWL_Y + 0.28, -3.55, 0.22, HOOD_COWL_Y + 0.44, -3.25, bevel=0.03)
    # Signature exterior black hood latches flush on the tapered front fender cheek (z=2.95)
    for sgn in (-1.0, 1.0):
        taper_x = 6.22 + (TUB_HALF - 6.22) * ((4.35 - 2.95) / 7.00)
        hx = sgn * (taper_x + 0.08)
        h.box('trim_black', hx - 0.16, BELT_Y - 0.90, 2.75, hx + 0.16, BELT_Y + 0.10, 3.16, bevel=0.05)
        h.box('trim_black', hx - 0.22, BELT_Y - 0.46, 2.70, hx + 0.22, BELT_Y - 0.24, 3.22, bevel=0.04)
    # Exterior hood hinges at rear corners (left & right)
    for sgn in (-1.0, 1.0):
        h.box('trim_black', sgn * 5.75 - 0.42, HOOD_COWL_Y - 0.08, -6.05, sgn * 5.75 + 0.42, HOOD_COWL_Y + 0.12, -5.45, bevel=0.03)
    return h


def build_grille():
    """Iconic 7-slot vertical JK Wrangler grille in Anvil Gray with dark radiator backing."""
    g = MeshBuilder('grille')
    y_bot, y_top = 6.18, 11.42
    half_w = 6.28
    # Dark radiator core behind grille slots
    g.box('radiator_dark', -half_w + 0.35, y_bot + 0.15, GRILLE_Z - 0.72, half_w - 0.35, y_top - 0.15, GRILLE_Z - 0.22)
    # Outer solid top and bottom rails of grille (Anvil Gray)
    g.box('anvil_gray', -half_w, y_top - 0.78, GRILLE_Z - 0.32, half_w, y_top + 0.02, GRILLE_Z + 0.16, bevel=0.10)
    g.box('anvil_gray', -half_w, y_bot, GRILLE_Z - 0.32, half_w, y_bot + 1.18, GRILLE_Z + 0.16, bevel=0.08)
    # Solid outer cheeks holding the round 7-inch headlights
    g.box('anvil_gray', 3.45, y_bot + 0.90, GRILLE_Z - 0.35, half_w, y_top - 0.55, GRILLE_Z + 0.14, bevel=0.10)
    g.box('anvil_gray', -half_w, y_bot + 0.90, GRILLE_Z - 0.35, -3.45, y_top - 0.55, GRILLE_Z + 0.14, bevel=0.10)
    # 8 vertical bars separating 7 signature vertical slots (center x in [-3.45, +3.45])
    slot_w = 0.58
    bar_w = 0.355
    x = -3.45
    for i in range(8):
        g.box('anvil_gray', x, y_bot + 1.05, GRILLE_Z - 0.30, x + bar_w, y_top - 0.65, GRILLE_Z + 0.18, bevel=0.05)
        x += bar_w + slot_w
    # Small Jeep badge letters plate at top center of grille
    g.box('silver_badge', -1.15, y_top - 0.56, GRILLE_Z + 0.12, 1.15, y_top - 0.32, GRILLE_Z + 0.21, bevel=0.02)
    return g


def build_headlight(name, sx):
    h = MeshBuilder(name)
    # Classic round 7" JK headlamp centered at x = ±4.88, y = 9.40
    cx, cy = sx * 4.88, 9.40
    h.cylinder('chrome', (cx, cy, GRILLE_Z - 0.08), (cx, cy, GRILLE_Z + 0.24), 1.02, 0.96, segs=24)
    h.cylinder('radiator_dark', (cx, cy, GRILLE_Z + 0.02), (cx, cy, GRILLE_Z + 0.25), 0.90, 0.90, segs=24)
    h.cylinder('headlight_lens', (cx, cy, GRILLE_Z + 0.08), (cx, cy, GRILLE_Z + 0.28), 0.84, 0.78, segs=24)
    return h


def build_turn_signal(name, sx):
    t = MeshBuilder(name)
    # Small round amber signal below each headlight in the JK grille fascia
    cx, cy = sx * 4.88, 7.62
    t.cylinder('trim_black', (cx, cy, GRILLE_Z - 0.02), (cx, cy, GRILLE_Z + 0.18), 0.38, 0.36, segs=18)
    t.cylinder('amber', (cx, cy, GRILLE_Z + 0.06), (cx, cy, GRILLE_Z + 0.23), 0.31, 0.28, segs=18)
    # Small amber front fender marker lamp on outer front slope of flare
    fx = sx * 8.62
    t.box('amber', fx - 0.36, 8.15, 3.82, fx + 0.36, 8.46, 4.16, bevel=0.04)
    return t


def build_front_bumper():
    b = MeshBuilder('front_bumper')
    # Chunky JK matte black front bumper spanning nearly tire-to-tire
    b.box('trim_black', -9.12, 4.35, GRILLE_Z - 0.15, 9.12, 6.22, FRONT_BUMPER_Z, bevel=0.20)
    # Lower front valance / chin air dam
    b.box('trim_black', -6.6, 3.62, GRILLE_Z - 0.10, 6.6, 4.45, FRONT_BUMPER_Z - 0.35, bevel=0.12)
    # Two front recovery tow hooks
    for sgn in (-1.0, 1.0):
        b.box('steel_dark', sgn * 3.15 - 0.26, 6.20, 5.25, sgn * 3.15 + 0.26, 6.72, 6.18, bevel=0.08)
    # Recessed round fog lamps in the front bumper
    for sgn in (-1.0, 1.0):
        b.cylinder('radiator_dark', (sgn * 4.55, 5.28, FRONT_BUMPER_Z - 0.18), (sgn * 4.55, 5.28, FRONT_BUMPER_Z + 0.04), 0.50, 0.50, segs=18)
        b.cylinder('headlight_lens', (sgn * 4.55, 5.28, FRONT_BUMPER_Z - 0.10), (sgn * 4.55, 5.28, FRONT_BUMPER_Z + 0.06), 0.36, 0.34, segs=18)
    return b


def build_rear_bumper():
    b = MeshBuilder('rear_bumper')
    b.box('trim_black', -9.12, 4.35, REAR_BUMPER_Z, 9.12, 6.25, TUB_REAR_Z + 0.10, bevel=0.20)
    # Recessed step notch under spare tire
    b.box('radiator_dark', -2.8, 5.75, REAR_BUMPER_Z - 0.02, 2.8, 6.28, TUB_REAR_Z + 0.08)
    # Rear red reflectors
    for sgn in (-1.0, 1.0):
        b.box('taillight_red', sgn * 6.85 - 0.62, 4.82, REAR_BUMPER_Z - 0.04, sgn * 6.85 + 0.62, 5.10, REAR_BUMPER_Z + 0.06, bevel=0.02)
    # Left recovery tow hook
    b.box('hook_red', 3.45, 3.85, REAR_BUMPER_Z - 0.25, 3.95, 4.38, REAR_BUMPER_Z + 0.65, bevel=0.06)
    return b


def build_fender_flare(name, z_center, front=True):
    """Build iconic JK wide flat-top trapezoidal matte black plastic fender flare (left side +x)."""
    f = MeshBuilder(name)
    if front:
        # Clean horizontal step down to bumper (z = +4.4) with wide flat JK top lip
        outer = [
            (z_center + 4.42, 6.20),
            (z_center + 4.35, 8.95),
            (z_center + 2.95, ARCH_TOP_Y),
            (z_center - 3.00, ARCH_TOP_Y),
            (z_center - 4.95, 8.15),
            (z_center - 5.15, 4.45),
        ]
        inner = [
            (z_center + 4.02, 6.20),
            (z_center + 3.92, 8.42),
            (z_center + 2.55, ARCH_TOP_Y - 0.72),
            (z_center - 2.60, ARCH_TOP_Y - 0.72),
            (z_center - 4.35, 7.82),
            (z_center - 4.55, 4.45),
        ]
    else:
        outer = [
            (z_center + 4.95, 4.45),
            (z_center + 4.85, 8.05),
            (z_center + 3.05, ARCH_TOP_Y),
            (z_center - 3.05, ARCH_TOP_Y),
            (z_center - 4.85, 8.15),
            (z_center - 5.05, 6.15),
        ]
        inner = [
            (z_center + 4.35, 4.45),
            (z_center + 4.25, 7.75),
            (z_center + 2.65, ARCH_TOP_Y - 0.72),
            (z_center - 2.65, ARCH_TOP_Y - 0.72),
            (z_center - 4.25, 7.80),
            (z_center - 4.45, 6.15),
        ]
    # Tuck inner edge firmly into tub/liner so no gap shows at any viewing angle
    x_in = TUB_HALF - 0.85 if front else TUB_HALF - 0.55
    x_out_top = FLARE_OUT
    x_out_mid = FLARE_OUT - 0.08
    for i in range(len(outer) - 1):
        za0, ya0 = outer[i]
        za1, ya1 = outer[i + 1]
        zb0, yb0 = inner[i]
        zb1, yb1 = inner[i + 1]
        pts = [
            (x_in, yb0, zb0), (x_in, yb1, zb1),
            (x_in, ya1, za1), (x_in, ya0, za0),
            (x_out_mid, yb0, zb0), (x_out_mid, yb1, zb1),
            (x_out_top, ya1, za1), (x_out_top, ya0, za0),
        ]
        f.hex_solid('trim_black', pts)
    return f


def build_side_step(name):
    s = MeshBuilder(name)
    # Matte black JK tubular/flat rocker side step under doors
    s.box('trim_black', TUB_HALF - 0.25, 3.85, -24.1, TUB_HALF + 1.15, 4.30, -5.3, bevel=0.10)
    # Support brackets
    for zc in (-7.5, -14.8, -22.2):
        s.box('steel_dark', 4.3, 4.10, zc - 0.22, TUB_HALF + 0.1, 4.55, zc + 0.22)
    return s


def build_door_front(name):
    d = MeshBuilder(name)
    x0, x1 = TUB_HALF - 0.10, TUB_HALF + 0.10
    z0, z1 = -15.35, -6.25
    # Lower painted door skin
    d.box('anvil_gray', x0, SILL_Y + 0.25, z0, x1, BELT_Y, z1, bevel=0.06)
    # Rear vertical B-pillar edge & top horizontal rail (stops cleanly at windshield rake z = -8.25!)
    d.box('anvil_gray', x0 - 0.05, BELT_Y, -15.35, x1 - 0.05, 16.95, -14.62, bevel=0.04)
    d.box('anvil_gray', x0 - 0.05, 16.45, -15.35, x1 - 0.05, 17.02, -8.08, bevel=0.04)
    # Sloped A-pillar window edge matching windshield rake (NO stray vertical post!)
    pts = [
        (x0 - 0.05, BELT_Y, -6.88), (x0 - 0.05, BELT_Y, -6.25),
        (x1 - 0.05, BELT_Y, -6.25), (x1 - 0.05, BELT_Y, -6.88),
        (x0 - 0.05, 16.98, -8.70), (x0 - 0.05, 16.98, -8.08),
        (x1 - 0.05, 16.98, -8.08), (x1 - 0.05, 16.98, -8.70),
    ]
    d.hex_solid('anvil_gray', pts)
    # Signature exposed external JK door hinges (2 per door!)
    for yh in (6.80, 9.95):
        d.box('anvil_gray', x1 - 0.06, yh - 0.26, -6.52, x1 + 0.28, yh + 0.26, -5.85, bevel=0.05)
        d.cylinder('trim_black', (x1 + 0.24, yh - 0.30, -6.22), (x1 + 0.24, yh + 0.30, -6.22), 0.11, 0.11, segs=10)
    # Black pull door handle + keyhole
    d.box('trim_black', x1 - 0.02, 10.15, -14.70, x1 + 0.28, 10.55, -13.15, bevel=0.05)
    d.cylinder('chrome', (x1 + 0.10, 9.75, -13.85), (x1 + 0.14, 9.75, -13.85), 0.10, 0.10, segs=12)
    return d


def build_door_rear(name):
    d = MeshBuilder(name)
    x0, x1 = TUB_HALF - 0.10, TUB_HALF + 0.10
    z0, z1 = -24.45, -15.55
    # Lower painted panel (notched slightly above rear wheel flare)
    d.box('anvil_gray', x0, SILL_Y + 0.25, -22.8, x1, BELT_Y, z1, bevel=0.06)
    d.box('anvil_gray', x0, ARCH_TOP_Y - 0.15, z0, x1, BELT_Y, -22.6, bevel=0.06)
    # Window pillars & top rail
    d.box('anvil_gray', x0 - 0.05, BELT_Y, -24.45, x1 - 0.05, 16.95, -23.75, bevel=0.04)
    d.box('anvil_gray', x0 - 0.05, BELT_Y, -16.25, x1 - 0.05, 16.95, -15.55, bevel=0.04)
    d.box('anvil_gray', x0 - 0.05, 16.45, -24.45, x1 - 0.05, 17.02, -15.55, bevel=0.04)
    # 2 exposed external rear door hinges
    for yh in (6.80, 9.95):
        d.box('anvil_gray', x1 - 0.06, yh - 0.26, -15.82, x1 + 0.28, yh + 0.26, -15.15, bevel=0.05)
        d.cylinder('trim_black', (x1 + 0.24, yh - 0.30, -15.50), (x1 + 0.24, yh + 0.30, -15.50), 0.11, 0.11, segs=10)
    # Black pull handle
    d.box('trim_black', x1 - 0.02, 10.15, -23.85, x1 + 0.28, 10.55, -22.30, bevel=0.05)
    return d


def build_tailgate():
    t = MeshBuilder('tailgate')
    t.box('anvil_gray', -6.35, 6.28, TUB_REAR_Z - 0.22, 6.35, BELT_Y, TUB_REAR_Z + 0.15, bevel=0.10)
    # Heavy exposed hinges on right (-x) side of JK swing gate
    for yh in (7.40, 10.15):
        t.box('trim_black', -6.55, yh - 0.34, TUB_REAR_Z - 0.42, -4.45, yh + 0.34, TUB_REAR_Z - 0.05, bevel=0.06)
        t.cylinder('trim_black', (-6.35, yh - 0.38, TUB_REAR_Z - 0.36), (-6.35, yh + 0.38, TUB_REAR_Z - 0.36), 0.14, 0.14, segs=10)
    # Black swing gate handle on left (+x) side
    t.box('trim_black', 4.35, 8.75, TUB_REAR_Z - 0.44, 5.85, 9.25, TUB_REAR_Z - 0.12, bevel=0.05)
    # Spare tire carrier bracket sticking back from tailgate
    t.box('steel_dark', -1.85, 7.85, SPARE_Z + 0.9, 1.85, 11.45, TUB_REAR_Z - 0.15, bevel=0.08)
    # High-mount 3rd brake light stalk rising above the spare tire
    t.box('trim_black', -0.45, 12.6, SPARE_Z + 1.05, 0.45, 14.75, SPARE_Z + 1.55, bevel=0.05)
    t.box('taillight_red', -1.25, 14.35, SPARE_Z + 0.92, 1.25, 14.88, SPARE_Z + 1.22, bevel=0.04)
    # Rear left license plate bracket (JK classic spot under left taillight)
    t.box('trim_black', 5.85, 6.45, TUB_REAR_Z - 0.36, 7.45, 7.65, TUB_REAR_Z - 0.02, bevel=0.04)
    return t


def build_windshield_frame():
    w = MeshBuilder('windshield_frame')
    # Iconic raised JK cowl panel with vent grilles
    w.box('anvil_gray', -TUB_HALF + 0.04, BELT_Y - 0.12, -6.30, TUB_HALF - 0.04, HOOD_COWL_Y + 0.08, -5.55, bevel=0.08)
    for sx in (-3.2, -1.6, 0.0, 1.6, 3.2):
        w.box('radiator_dark', sx - 0.62, HOOD_COWL_Y + 0.04, -6.08, sx + 0.62, HOOD_COWL_Y + 0.11, -5.80)
    # Raked windshield pillars (A-pillars) + top header + bottom rail
    for sgn in (-1.0, 1.0):
        xi = sgn * 6.85
        xo = sgn * (TUB_HALF - 0.18)
        x0, x1 = min(xi, xo), max(xi, xo)
        pts = [
            (x0, HOOD_COWL_Y, -6.28), (x1, HOOD_COWL_Y, -6.28),
            (x1, HOOD_COWL_Y, -5.72), (x0, HOOD_COWL_Y, -5.72),
            (x0, 17.55, -8.52), (x1, 17.55, -8.52),
            (x1, 17.55, -7.95), (x0, 17.55, -7.95),
        ]
        w.hex_solid('anvil_gray', pts)
        # Signature exposed exterior fold-down windshield hinge blocks!
        w.box('anvil_gray', sgn * 7.22 - 0.36, HOOD_COWL_Y - 0.35, -6.18, sgn * 7.22 + 0.36, HOOD_COWL_Y + 0.52, -5.58, bevel=0.06)
    # Top windshield header bar
    w.box('anvil_gray', -TUB_HALF + 0.18, 16.95, -8.58, TUB_HALF - 0.18, 17.68, -7.95, bevel=0.10)
    # Bottom cowl lip + twin black windshield wipers
    w.box('anvil_gray', -TUB_HALF + 0.18, HOOD_COWL_Y - 0.05, -6.30, TUB_HALF - 0.18, HOOD_COWL_Y + 0.45, -5.78, bevel=0.06)
    for sx in (-3.2, 2.2):
        w.cylinder('trim_black', (sx, HOOD_COWL_Y + 0.42, -5.76), (sx + 3.25, HOOD_COWL_Y + 1.05, -6.10), 0.08, 0.06, segs=8)
    # Short radio mast antenna on front right fender
    w.cylinder('trim_black', (-7.20, BELT_Y + 0.02, -4.65), (-7.20, 17.95, -4.75), 0.06, 0.03, segs=8)
    return w


def build_hardtop():
    """Textured matte black 3-piece Freedom Top hardtop."""
    t = MeshBuilder('hardtop')
    # Roof slab with gentle chamfer + rain gutters/drip rails
    t.box('hardtop_black', -TUB_HALF + 0.20, 16.95, -35.15, TUB_HALF - 0.20, ROOF_Y, -8.35, bevel=0.22)
    # Drip rails running along top edges
    for sgn in (-1.0, 1.0):
        t.box('hardtop_black', sgn * (TUB_HALF - 0.16) - 0.10, 16.88, -34.8, sgn * (TUB_HALF - 0.16) + 0.10, 17.12, -8.60, bevel=0.03)
    # Freedom panel seam line above front seats
    t.box('radiator_dark', -TUB_HALF + 0.25, ROOF_Y - 0.02, -16.12, TUB_HALF - 0.25, ROOF_Y + 0.03, -15.96)
    # Solid matte black C-pillars (behind rear doors) & D-pillars (rear corners)
    for sgn in (-1.0, 1.0):
        x0, x1 = (TUB_HALF - 0.72, TUB_HALF - 0.12) if sgn > 0 else (-TUB_HALF + 0.12, -TUB_HALF + 0.72)
        t.box('hardtop_black', x0, BELT_Y - 0.02, -25.85, x1, 17.15, -24.45, bevel=0.06)   # C-pillar
        t.box('hardtop_black', x0, BELT_Y - 0.02, -35.58, x1, 17.15, -34.25, bevel=0.08)   # D-pillar
        t.box('hardtop_black', x0, BELT_Y - 0.02, -35.55, x1, BELT_Y + 0.58, -24.45, bevel=0.06)  # lower frame sill
    # Solid black rear upper header above liftglass
    t.box('hardtop_black', -TUB_HALF + 0.20, 16.55, -35.50, TUB_HALF - 0.20, 17.45, -34.85, bevel=0.10)
    # Small black top strips for rear side cargo corners
    for sgn in (-1.0, 1.0):
        t.box('hardtop_black', sgn * 7.20 - 0.52, BELT_Y - 0.02, -35.56, sgn * 7.20 + 0.52, 17.20, -34.85, bevel=0.08)
    return t


def build_mirror(name):
    m = MeshBuilder(name)
    # Sturdy black side mirror arm + boxy JK mirror head extending to x = +10.45
    m.box('trim_black', TUB_HALF - 0.02, 11.45, -8.35, TUB_HALF + 1.05, 11.88, -7.85, bevel=0.06)
    m.box('trim_black', TUB_HALF + 0.90, 11.35, -8.45, TUB_HALF + 2.68, 13.05, -7.65, bevel=0.12)
    m.box('alloy_silver', TUB_HALF + 1.02, 11.48, -8.48, TUB_HALF + 2.56, 12.92, -8.40)
    return m


def build_windshield():
    g = MeshBuilder('windshield')
    pts = [
        (-6.90, HOOD_COWL_Y + 0.35, -6.10), (6.90, HOOD_COWL_Y + 0.35, -6.10),
        (6.90, HOOD_COWL_Y + 0.35, -5.96), (-6.90, HOOD_COWL_Y + 0.35, -5.96),
        (-6.90, 17.02, -8.30), (6.90, 17.02, -8.30),
        (6.90, 17.02, -8.16), (-6.90, 17.02, -8.16),
    ]
    g.hex_solid('glass_front', pts)
    return g


def build_door_glass_front(name):
    g = MeshBuilder(name)
    pts = [
        (TUB_HALF - 0.24, BELT_Y, -14.70), (TUB_HALF - 0.24, BELT_Y, -6.78),
        (TUB_HALF - 0.14, BELT_Y, -6.78), (TUB_HALF - 0.14, BELT_Y, -14.70),
        (TUB_HALF - 0.24, 16.52, -14.70), (TUB_HALF - 0.24, 16.52, -8.52),
        (TUB_HALF - 0.14, 16.52, -8.52), (TUB_HALF - 0.14, 16.52, -14.70),
    ]
    g.hex_solid('glass_front', pts)
    return g


def build_door_glass_rear(name):
    g = MeshBuilder(name)
    g.box('glass_tint', TUB_HALF - 0.24, BELT_Y, -23.82, TUB_HALF - 0.14, 16.52, -16.18)
    return g


def build_hardtop_glass():
    g = MeshBuilder('hardtop_glass')
    # Deep-tinted side cargo windows
    for sgn in (-1.0, 1.0):
        x0, x1 = (TUB_HALF - 0.32, TUB_HALF - 0.20) if sgn > 0 else (-TUB_HALF + 0.20, -TUB_HALF + 0.32)
        g.box('glass_tint', x0, BELT_Y + 0.52, -34.35, x1, 16.65, -25.75)
    # Rear swing-up liftglass + rear wiper blade
    g.box('glass_tint', -6.75, BELT_Y + 0.10, -35.50, 6.75, 16.60, -35.34)
    g.cylinder('trim_black', (0.0, 12.15, -35.60), (-2.65, 12.45, -35.60), 0.08, 0.06, segs=8)
    return g


def build_taillight(name, sx):
    """Iconic proud rectangular JK taillights on rear corners (red + white reverse)."""
    t = MeshBuilder(name)
    cx = sx * 7.08
    t.box('trim_black', cx - 0.62, 7.65, TUB_REAR_Z - 0.65, cx + 0.62, 9.75, TUB_REAR_Z + 0.06, bevel=0.09)
    t.box('taillight_red', cx - 0.48, 8.22, TUB_REAR_Z - 0.72, cx + 0.48, 9.60, TUB_REAR_Z - 0.50, bevel=0.05)
    t.box('reverse_white', cx - 0.44, 7.80, TUB_REAR_Z - 0.70, cx + 0.44, 8.15, TUB_REAR_Z - 0.52, bevel=0.04)
    return t


# ---------------------------------------------------------------- glTF 2.0 GLB export
def export_glb(path, meshes):
    buf = bytearray()
    buffer_views = []
    accessors = []
    gltf_meshes = []
    gltf_nodes = []

    def add_chunk(data, target):
        while len(buf) % 4 != 0:
            buf.append(0)
        offset = len(buf)
        buf.extend(data)
        bv = len(buffer_views)
        buffer_views.append({'buffer': 0, 'byteOffset': offset, 'byteLength': len(data), 'target': target})
        return bv

    for m in meshes:
        primitives = []
        for mi in sorted(m.prims.keys()):
            p = m.prims[mi]
            if not p['idx']:
                continue
            pos = p['pos']
            nor = p['nor']
            idx = p['idx']
            pb = struct.pack(f'<{len(pos)}f', *pos)
            nb = struct.pack(f'<{len(nor)}f', *nor)
            use_u32 = max(idx) >= 65535
            ib = struct.pack(f'<{len(idx)}{"I" if use_u32 else "H"}', *idx)
            bv_p = add_chunk(pb, 34962)
            bv_n = add_chunk(nb, 34962)
            bv_i = add_chunk(ib, 34963)
            xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
            a_p = len(accessors)
            accessors.append({
                'bufferView': bv_p, 'componentType': 5126, 'count': len(xs), 'type': 'VEC3',
                'min': [min(xs), min(ys), min(zs)], 'max': [max(xs), max(ys), max(zs)],
            })
            a_n = len(accessors)
            accessors.append({'bufferView': bv_n, 'componentType': 5126, 'count': len(xs), 'type': 'VEC3'})
            a_i = len(accessors)
            accessors.append({'bufferView': bv_i, 'componentType': 5125 if use_u32 else 5123, 'count': len(idx), 'type': 'SCALAR'})
            primitives.append({'attributes': {'POSITION': a_p, 'NORMAL': a_n}, 'indices': a_i, 'material': mi})
        mi_gltf = len(gltf_meshes)
        gltf_meshes.append({'name': m.name, 'primitives': primitives})
        gltf_nodes.append({'name': m.name, 'mesh': mi_gltf})

    while len(buf) % 4 != 0:
        buf.append(0)

    doc = {
        'asset': {'version': '2.0', 'generator': 'garage jeep-wrangler-unlimited-2014 build.py'},
        'scene': 0,
        'scenes': [{'nodes': list(range(len(gltf_nodes)))}],
        'nodes': gltf_nodes,
        'materials': MATERIALS,
        'meshes': gltf_meshes,
        'buffers': [{'byteLength': len(buf)}],
        'bufferViews': buffer_views,
        'accessors': accessors,
    }
    js = json.dumps(doc, separators=(',', ':')).encode('utf-8')
    while len(js) % 4 != 0:
        js += b' '
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, total))
        f.write(struct.pack('<I4s', len(js), b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s', len(buf), b'BIN\x00'))
        f.write(buf)
    print(f'wrote {path} ({total / 1024:.1f} KB, {len(gltf_nodes)} objects)')


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else '/tmp/jeep-out'
    os.makedirs(out_dir, exist_ok=True)

    # ---- base.glb: wheels, brakes, underbody axles/frame, interior silhouette
    wf_t, wf_r = build_tire_and_rim('wheel_front', 'wheel_front_rim', TRACK_HALF, TIRE_Y, 0.0, axis='x', outward=1)
    wr_t, wr_r = build_tire_and_rim('wheel_rear', 'wheel_rear_rim', TRACK_HALF, TIRE_Y, REAR_AXLE_Z, axis='x', outward=1)
    bf = build_brake('brake_front', TRACK_HALF, TIRE_Y, 0.0)
    br = build_brake('brake_rear', TRACK_HALF, TIRE_Y, REAR_AXLE_Z)
    base_meshes = [
        wf_t, wf_t.mirrored_copy('wheel_front_r'),
        wf_r, wf_r.mirrored_copy('wheel_front_rim_r'),
        wr_t, wr_t.mirrored_copy('wheel_rear_r'),
        wr_r, wr_r.mirrored_copy('wheel_rear_rim_r'),
        bf, bf.mirrored_copy('brake_front_r'),
        br, br.mirrored_copy('brake_rear_r'),
        build_underbody(),
        build_interior(),
    ]
    export_glb(os.path.join(out_dir, 'base.glb'), base_meshes)

    # ---- body.glb: outer body, 7-slot grille, lights, flares, hardtop, glass, bumpers, rear spare
    ff = build_fender_flare('fender_flare_front', 0.0, front=True)
    fr = build_fender_flare('fender_flare_rear', REAR_AXLE_Z, front=False)
    ss = build_side_step('side_step')
    df = build_door_front('door_front')
    dr = build_door_rear('door_rear')
    mr = build_mirror('mirror')
    dgf = build_door_glass_front('door_glass_front')
    dgr = build_door_glass_rear('door_glass_rear')
    sp_t, sp_r = build_tire_and_rim('spare_tire', 'spare_rim', 0.0, 9.75, SPARE_Z, axis='z', outward=-1)

    body_meshes = [
        build_body_tub(),
        build_hood(),
        build_grille(),
        build_headlight('headlight', 1.0),
        build_headlight('headlight_r', -1.0),
        build_turn_signal('turn_signal', 1.0),
        build_turn_signal('turn_signal_r', -1.0),
        build_front_bumper(),
        build_rear_bumper(),
        ff, ff.mirrored_copy('fender_flare_front_r'),
        fr, fr.mirrored_copy('fender_flare_rear_r'),
        ss, ss.mirrored_copy('side_step_r'),
        df, df.mirrored_copy('door_front_r'),
        dr, dr.mirrored_copy('door_rear_r'),
        build_tailgate(),
        build_windshield_frame(),
        build_hardtop(),
        mr, mr.mirrored_copy('mirror_r'),
        build_windshield(),
        dgf, dgf.mirrored_copy('door_glass_front_r'),
        dgr, dgr.mirrored_copy('door_glass_rear_r'),
        build_hardtop_glass(),
        build_taillight('taillight', 1.0),
        build_taillight('taillight_r', -1.0),
        sp_t, sp_r,
    ]
    export_glb(os.path.join(out_dir, 'body.glb'), body_meshes)


if __name__ == '__main__':
    main()
