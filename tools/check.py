"""Checks built cards for the mistakes the inspector can't see:

- glb: each part's boxes are its node's mesh in models/systems/<id>.glb, no more and no fewer (the post-pass merges
  a part's boxes into its node);
- rest: each clip ends where it began (a move left undone would make the last frame jump back to rest);
- flicker: no two boxes lie with faces in one plane, facing the same way, where they overlap (they'd z-fight).

    python tools/check.py            every card
    python tools/check.py gb ps2     those cards
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

import systems  # noqa: E402
from craft.model import Box, _rotate  # noqa: E402
from craft.motion import FPS  # noqa: E402
from craft.postpass import read_glb  # noqa: E402

TOLERANCE = {'position': 0.25, 'rotation': 3.0, 'scale': 0.03}


def check_glb(m):
    doc, _ = read_glb((ROOT / 'models' / 'systems' / f'{m.id}.glb').read_bytes())
    got = {}
    for n in doc['nodes']:
        if 'mesh' in n:
            prims = doc['meshes'][n['mesh']]['primitives']
            got[n.get('name')] = sum(doc['accessors'][p['attributes']['POSITION']]['count'] for p in prims) // 24
    want = {p.name: sum(1 for c in p.children if isinstance(c, Box)) for p in m.root.parts()}
    return [f'{k} has {v} boxes, its node {got.get(k, 0)}' for k, v in want.items() if v != got.get(k, 0)]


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


def main():
    registry = systems.load_all()
    for module, error in systems.ERRORS.items():
        print(f'tools/systems/{module}.py did not load: {error}')
    ids = sys.argv[1:] or sorted(registry)
    failed = 0
    for mid in ids:
        m = registry[mid](mid)
        problems = []
        for name, fn in (('glb', check_glb), ('rest', check_rest), ('flicker', check_flicker)):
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
