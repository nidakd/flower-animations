"""Çiçeklerin sıfırdan oluşması. Her kurucu grow(g) döndürür: g=0 boş sahne, g=1 bitmiş çizim."""
import math

import numpy as np

UZAK = 1e5  # henüz oluşmamış parçalar ekran dışına alınır


def step(g, a, b):
    x = np.clip((g - a) / (b - a), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def lilies(m, s):
    root = s.pivot
    green, bud_pos, bud_paint = s.green_paint, s.bud.pos, s.bud_paint
    far = np.linalg.norm(s.green.pos - root, axis=1)
    size = [l.size for l in s.lilies]
    paint = [(l.paint, l.line_paint) for l in s.lilies]
    stamen, anthers = m.STAMEN_SCALE, s._anthers
    empty = (np.zeros(0, np.int64), np.zeros((0, 3), np.float32), np.zeros(0, np.int64), np.zeros(0, np.float32))

    def grow_anthers(lily, *rest):
        if lily.open < 0.03:
            return empty
        cell, color, part, alpha = anthers(lily, *rest)
        return cell, color, part, alpha * lily.open

    s._anthers = grow_anthers

    def grow(g):
        reach = 1.75 * float(step(g, 0.0, 0.62)) + 0.001
        s.green_paint = green * (1 - step(far, reach - 0.10, reach + 0.001))[:, None].astype(np.float32) if g < 1 else green
        for i, lily in enumerate(s.lilies):
            start = (0.44, 0.34)[i]
            k = max(0.02, float(step(g, start, start + 0.34)))
            lily.open = float(step(g, start + 0.16, start + 0.54))
            lily.size = size[i] * k
            lily.paint, lily.line_paint = paint[i][0] * np.float32(k * k * step(k, 0.02, 0.2)), paint[i][1] * np.float32(k * k * lily.open)
        k = max(0.02, float(step(g, 0.40, 0.80)))
        s.bud.pos, s.bud_paint = bud_pos * np.float32(k), bud_paint * np.float32(k * k * step(k, 0.02, 0.2))
        opened = float(np.mean([l.open for l in s.lilies]))
        m.PETAL_PROFILE = np.asarray(m.PETAL_PROFILE) * (0.10 + 0.90 * opened)
        m.STAMEN_SCALE = stamen * (0.35 + 0.65 * opened)
        s.smoke = s.smoke * np.float32(step(g, 0.15, 0.9))
        s.spark_light, s.glitter_light = s.spark_light * step(g, 0.8, 1), s.glitter_light * step(g, 0.6, 1)
    return grow


def heart(m, p):
    h, rng = p.heart, np.random.default_rng(9)
    home, light, n = h.anchor, h.light, len(h.anchor)
    way = rng.normal(0, 1, (n, 3))
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    start = way * rng.uniform(1.3, 2.4, (n, 1)) * [1.0, 1.5, 0.7]
    y = home[:, 1]
    # Sözler alttan üste doğru, biraz dağınık sırayla yerine oturur.
    late = 0.02 + 0.50 * (0.6 * (y - y.min()) / (y.max() - y.min()) + 0.4 * rng.random(n))
    spin = 1.6 * rng.choice([-1, 1], n)

    def grow(g):
        k = step(g, late, late + 0.42)
        a = spin * (1 - k)
        place = home * k[:, None] + start * (1 - k)[:, None]
        c, s = np.cos(a), np.sin(a)
        h.anchor = np.stack([place[:, 0] * c + place[:, 2] * s, place[:, 1], -place[:, 0] * s + place[:, 2] * c], 1)
        h.light = light * step(g, late, late + 0.30)
        h.stars.light = h.stars.light * step(g, 0.7, 1.0)
    return grow


def kokina(m, s):
    b, rng = s.bouquet, np.random.default_rng(9)
    solid, kind = b.solid, b.solid.kind
    place0, (base0, local0, normal0, color0) = solid.place, b.leaves
    radius0, berry0, ice0, bulb0 = b.berry_radius, b.berry_place, b.ice, m.BULB_LIGHT
    middle = np.array(m.DOME_CENTER, np.float32)
    knot = np.array([0, m.KNOT, 0], np.float32)

    ways = np.array(m.ORANGES + m.CONES + m.GIFTS, np.float32)
    ways /= np.linalg.norm(ways, axis=1, keepdims=True)
    spots = np.array([b._surface(w, -m.ORNAMENT_RISE) for w in ways], np.float32)
    trim = np.flatnonzero(np.isin(kind, (m.ORANGE_M, m.CONE_M, m.GIFT_M)) | ((kind == m.RIBBON_M) & (place0[:, 1] < m.KNOT - 70)))
    owner = np.argmin(np.linalg.norm(place0[trim, None] - spots[None], axis=2), axis=1)
    stem, paper = np.flatnonzero(kind == m.STEM_M), np.flatnonzero(kind == m.PAPER_M)
    bow = np.flatnonzero((kind == m.RIBBON_M) & (place0[:, 1] >= m.KNOT - 70))

    def order(points):  # buket ortadan dışa doğru dolar
        far = np.linalg.norm(points - knot, axis=1)
        return np.clip((far - far.min()) / (np.percentile(far, 98) - far.min()), 0, 1)

    leaf_late = 0.30 + 0.26 * order(base0) + rng.uniform(0, 0.06, len(base0))
    berry_late = 0.48 + 0.24 * order(berry0) + rng.uniform(0, 0.08, len(berry0))
    berry_late[b.berry_snow] = rng.uniform(0.78, 0.88, b.berry_snow.sum())
    first = b.snow_from - len(m.FALLEN)
    berry_late[first:b.snow_from] = np.linspace(0.62, 0.82, len(m.FALLEN))
    crystal = np.unique(ice0[0], axis=0, return_inverse=True)[1].ravel()
    ice_late = rng.uniform(0.0, 0.22, crystal.max() + 1)[crystal]

    def hide(points, k):
        points = points.copy()
        points[k < 0.02, 0] += UZAK
        return points

    ground, now = s._ground, {"g": 1.0}

    def grow_ground(glow):
        """Buketin gölgesi ve kırmızı yansıması buketle birlikte belirir."""
        g = now["g"]
        ground(glow * float(step(g, 0.55, 1.0)))
        if g >= 1:
            return
        cell = np.flatnonzero(s.kind == m.GROUND_M)
        z = s.depth[cell]
        x = (cell % s.width + 0.5 - s.width / 2) / s.k * (1 - z / m.CAMERA_DISTANCE)
        shade = 1 - 0.62 * np.exp(-((x + 135 * s.light[0]) / 105) ** 2 - ((z + 30) / 78) ** 2) - 0.30 * np.exp(-(np.hypot(x, z * 0.8) / 48) ** 2)
        part = float(step(g, 0.05, 0.60))
        s.image[cell] *= ((1 - part) / np.clip(shade, 0.1, 1) + part)[:, None].astype(np.float32)

    s._ground = grow_ground

    def grow(g):
        now["g"] = g
        if g >= 1:
            solid.place, b.leaves, b.ice = place0, (base0, local0, normal0, color0), ice0
            b.berry_radius, b.berry_place, m.BULB_LIGHT = radius0, berry0, bulb0
            return
        place = place0.copy()
        top = m.STEM_END[1] - 420 * float(step(g, 0.02, 0.42))
        place[stem[place0[stem, 1] < top], 0] += UZAK
        k = float(step(g, 0.12, 0.46))
        place[paper] = knot + (place0[paper] - knot) * np.array([0.15 + 0.85 * k, k, 0.15 + 0.85 * k], np.float32)
        if k < 0.02:
            place[paper, 0] += UZAK
        k = float(step(g, 0.36, 0.58))
        place[bow] = knot + (place0[bow] - knot) * np.float32(k)
        if k < 0.02:
            place[bow, 0] += UZAK
        k = step(g, 0.50 + 0.04 * np.arange(len(spots)), 0.68 + 0.04 * np.arange(len(spots)))[owner]
        place[trim] = hide(spots[owner] + (place0[trim] - spots[owner]) * k[:, None], k)
        solid.place = place.astype(np.float32)
        k = step(g, leaf_late, leaf_late + 0.20)
        b.leaves = hide(base0, k), (local0 * k[:, None, None, None]).astype(np.float32), normal0, color0
        k = step(g, berry_late, berry_late + 0.12)
        b.berry_radius = np.maximum(radius0 * k, 1e-3).astype(np.float32)
        drop = berry0.copy()
        drop[first:b.snow_from, 1] -= 260 * (1 - step(g, berry_late, berry_late + 0.16)[first:b.snow_from]) ** 2
        b.berry_place = drop
        k = step(g, ice_late, ice_late + 0.32)
        b.ice = (hide(ice0[0], k), (ice0[1] * k[:, None]).astype(np.float32), *ice0[2:])
        m.BULB_LIGHT = bulb0 * float(step(g, 0.82, 1.0))
        b.berry_glint = b.berry_glint * step(g, 0.8, 1.0)
        s.sparkle_glow = s.sparkle_glow * step(g, 0.75, 1.0)
    return grow
