"""Checks the cards for the mistakes the launcher's model inspector can't see:

- rest: each clip ends where it began (a move left undone would make the last frame jump back to rest);
- flicker: no two boxes lie with faces in one plane, facing the same way, where they overlap (they'd z-fight);
- collide: no parts pass through each other in a clip (a pad hopping into its console, a mouse into a keyboard).

    python tools/check.py            every card
    python tools/check.py gb ps2     those cards
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

import systems  # noqa: E402
from craft.model import _rotate  # noqa: E402
from craft.motion import FPS  # noqa: E402

TOLERANCE = {'position': 0.25, 'rotation': 3.0, 'scale': 0.03}


def check_rest(m):
    bad = []
    for clip in m.clips:
        for (part, channel), layers in clip.layers.items():
            for t in (clip.length - 1 / FPS, clip.length):
                v = clip._value(layers, channel, t)
                rest = 1.0 if channel == 'scale' else 0.0
                for k in range(3):
                    d = v[k] - rest
                    if channel == 'rotation':
                        d = (d + 180) % 360 - 180
                    if abs(d) > TOLERANCE[channel]:
                        bad.append(f'{part.name}.{channel} ends at {v[k]:.2f}')
        for (part, channel), keys in clip.steps.items():
            last = max(keys, key=lambda k: k[0])
            rest = (1, 1, 1) if channel == 'scale' else (0, 0, 0)
            if any(abs(a - b) > 1e-6 for a, b in zip(last[1], rest)):
                bad.append(f'{part.name}.{channel} held at {last[1]}')
    return sorted(set(bad))


def _aabb(box):
    """The box in the card's frame (before its pose), or None if a turn leaves it out of line with the axes."""
    pts = []
    for p in box.corners():
        for part in box.part.chain():
            if part.parent is None or part.parent.parent is None:
                break  # root and turn: the pose
            p = _rotate(p, part.rot, part.pivot)
        pts.append(p)
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    if all(min(abs(p[i] - lo[i]), abs(p[i] - hi[i])) < 1e-4 for p in pts for i in range(3)):
        return lo, hi
    return None


def _buried(boxes, skip, ax, sign, coord, u, v, ru, rv):
    """Whether a face's patch (on plane ax = coord, facing sign, over ru x rv) is inside another box at rest, so it
    can't be seen however it fights (a picture waiting behind a screen's glass, a cartridge's foot in its slot)."""
    points = [(a, b) for a in (ru[0] + 0.05, (ru[0] + ru[1]) / 2, ru[1] - 0.05)
              for b in (rv[0] + 0.05, (rv[0] + rv[1]) / 2, rv[1] - 0.05)]
    for pa, pb in points:
        p = [0.0, 0.0, 0.0]
        p[ax], p[u], p[v] = coord + sign * 0.01, pa, pb
        if not any(o not in skip and all(lo[k] - 1e-4 <= p[k] <= hi[k] + 1e-4 for k in range(3)) for o, (lo, hi) in boxes):
            return False
    return True


def check_flicker(m):
    boxes = [(b, a) for b in m.root.boxes() if (a := _aabb(b))]
    if not boxes:
        return []
    floor = min(a[0][1] for _, a in boxes)
    found = []
    for i, (bi, (lo1, hi1)) in enumerate(boxes):
        for bj, (lo2, hi2) in boxes[i + 1:]:
            for ax in range(3):
                u, v = [k for k in range(3) if k != ax]
                ru = (max(lo1[u], lo2[u]), min(hi1[u], hi2[u]))
                rv = (max(lo1[v], lo2[v]), min(hi1[v], hi2[v]))
                if ru[1] - ru[0] <= 1e-3 or rv[1] - rv[0] <= 1e-3:
                    continue
                for side, sign, c1, c2 in (('+', 1, hi1[ax], hi2[ax]), ('-', -1, lo1[ax], lo2[ax])):
                    if abs(c1 - c2) >= 1e-3:
                        continue
                    if ax == 1 and sign < 0 and c1 <= floor + 1e-3:
                        continue  # both on the table: only an upturned card shows its underside
                    if _buried(boxes, (bi, bj), ax, sign, c1, u, v, ru, rv):
                        continue
                    found.append(f"{bi.name}/{bj.name} {'xyz'[ax]}{side}{round(c1, 2)}")
    return found


# -- parts passing through each other ----------------------------------------------------------------------------------
DEPTH = 0.3    # how far two parts may pass into each other, unseen (pixels)
PRESS = 0.8    # how far a button goes into what it's on, by design
RATE = 15      # moments a second to look at


def _euler(rx, ry, rz):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    # Rz * Ry * Rx, as model._rot_matrix
    return ((cc * cb, cc * sb * sa - sc * ca, cc * sb * ca + sc * sa),
            (sc * cb, sc * sb * sa + cc * ca, sc * sb * ca - cc * sa),
            (-sb, cb * sa, cb * ca))


def _compose(m1, t1, m2, t2):
    m = tuple(tuple(sum(m1[i][k] * m2[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    t = tuple(sum(m1[i][k] * t2[k] for k in range(3)) + t1[i] for i in range(3))
    return m, t


def _poses(model, clip, t):
    """Each part's place at t, as (3x3 matrix, translation) taking a point relative to its pivot to the card's frame;
    at rest if clip is None."""
    out = {}
    for part in model.root.parts():
        parent = part.parent
        pp = parent.pivot if parent else (0.0, 0.0, 0.0)
        pos, rot, scl = ((0.0,) * 3, (0.0,) * 3, (1.0,) * 3) if clip is None else (
            clip.value(part, 'position', t), clip.value(part, 'rotation', t), clip.value(part, 'scale', t))
        if part.rest_scale is not None:
            scl = tuple(part.rest_scale + c - 1 for c in scl)
        r = _euler(*(part.rot[i] + rot[i] for i in range(3)))
        m = tuple(tuple(r[i][j] * scl[j] for j in range(3)) for i in range(3))
        local = (m, tuple(part.pivot[i] - pp[i] + pos[i] for i in range(3)))
        out[part] = _compose(*out[parent], *local) if parent else local
    return out


def _corners(box, pose):
    m, t = pose
    out = []
    for c in box.corners():
        rel = [c[i] - box.part.pivot[i] for i in range(3)]
        out.append(tuple(sum(m[i][k] * rel[k] for k in range(3)) + t[i] for i in range(3)))
    return out


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _axes(a, b):
    edges = [[tuple(c[4][i] - c[0][i] for i in range(3)), tuple(c[2][i] - c[0][i] for i in range(3)),
              tuple(c[1][i] - c[0][i] for i in range(3))] for c in (a, b)]
    axes = [_cross(e[i], e[j]) for e in edges for i, j in ((0, 1), (1, 2), (2, 0))]
    return axes + [_cross(ea, eb) for ea in edges[0] for eb in edges[1]]


def _overlap(a, b):
    """How far two boxes (their eight corners, box.corners()'s order) overlap along the axis that parts them most, or
    if one parts them, minus the widest gap it leaves between them."""
    least = math.inf
    for ax in _axes(a, b):
        n = math.sqrt(sum(v * v for v in ax))
        if n < 1e-9:
            continue
        pa = [sum(p[i] * ax[i] for i in range(3)) / n for p in a]
        pb = [sum(p[i] * ax[i] for i in range(3)) / n for p in b]
        least = min(least, min(max(pa), max(pb)) - max(min(pa), min(pb)))
    return least


def _chain(part):
    out = []
    while part is not None:
        out.append(part)
        part = part.parent
    return out


def _apart(a, b, moving):
    """Whether a clip moves a's and b's parts relative to each other (a moving part between either and their common
    ancestor)."""
    ca, cb = _chain(a), _chain(b)
    common = next(p for p in ca if p in cb)
    return any(p in moving for p in ca[:ca.index(common)] + cb[:cb.index(common)])


def _limit(a, b, touching):
    """How far boxes of parts a and b may overlap; None if they may meet as they like (lamps; figures with figures).
    Boxes touching at rest may press into each other (a button, a key, a lever on what it stands on); others, a pad,
    a mouse, a cartridge, may hardly touch."""
    kinds = {a.kind, b.kind}
    if 'lamp' in kinds or kinds == {'figure'}:
        return None
    return PRESS if touching or 'button' in kinds else DEPTH


def check_collide(m):
    """Boxes of parts a clip moves apart, apart at rest, that overlap by more than their limit at some moment."""
    boxes = [b for b in m.root.boxes() if not b.part.virtual and all(b.to[i] - b.frm[i] > 1e-6 for i in range(3))]
    found = {}
    for clip in m.clips:
        moving = {p for p, _ in list(clip.layers) + list(clip.steps)}
        rest = _poses(m, None, 0.0)
        at_rest = {b: _corners(b, rest[b.part]) for b in boxes}
        pairs = []
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                if a.part is b.part or not _apart(a.part, b.part, moving):
                    continue
                apart = _overlap(at_rest[a], at_rest[b])
                limit = _limit(a.part, b.part, apart > -0.05)
                if limit is not None and apart <= 1e-3:
                    pairs.append((a, b, limit))
        for k in range(1, round(clip.length * RATE)):
            t = k / RATE
            poses = _poses(m, clip, t)
            placed = {}
            for a, b, limit in pairs:
                ca = placed.get(a) or placed.setdefault(a, _corners(a, poses[a.part]))
                cb = placed.get(b) or placed.setdefault(b, _corners(b, poses[b.part]))
                if any(max(p[i] for p in ca) < min(p[i] for p in cb) or max(p[i] for p in cb) < min(p[i] for p in ca)
                       for i in range(3)):
                    continue
                d = _overlap(ca, cb)
                key = f'{a.name} through {b.name}'
                if d > limit + 1e-3 and d > found.get(key, (0, 0))[0]:   # at the limit is within it
                    found[key] = (d, t)
    return [f'{k} by {d:.2f} at {t:.2f} s' for k, (d, t) in sorted(found.items(), key=lambda kv: -kv[1][0])]



def main():
    registry = systems.load_all()
    for module, error in systems.ERRORS.items():
        print(f'tools/systems/{module}.py did not load: {error}')
    ids = sys.argv[1:] or sorted(registry)
    failed = 0
    for mid in ids:
        m = registry[mid](mid)
        problems = []
        for name, fn in (('rest', check_rest), ('flicker', check_flicker), ('collide', check_collide)):
            found = fn(m)
            if found:
                problems.append(f'{name}: ' + '; '.join(found))
        if problems:
            failed += 1
            print(f'{mid}: ' + ' | '.join(problems))
    print(f'{len(ids) - failed} of {len(ids)} cards pass')
    sys.exit(1 if failed or systems.ERRORS else 0)


if __name__ == '__main__':
    main()
