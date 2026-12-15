"""Clips as layers of moves: each move adds to one part's position, rotation or scale over its own span of time, and
the sum is sampled at 30 frames a second (craft.gltf thins the samples a straight line between their neighbours can
stand in for). Every clip starts and ends at the rest pose, as the launcher needs of a focused clip (it blends in
from rest).

Positions are offsets in pixels in the part's parent's frame, rotations degrees (Blockbench's ZYX Euler) about the
part's pivot, scales factors about the pivot (1 is rest; a move's scale is added to it).
"""
import math
from collections import defaultdict

FPS = 30
TOLERANCE = {'position': 0.03, 'rotation': 0.25, 'scale': 0.004}
REST = {'position': (0.0, 0.0, 0.0), 'rotation': (0.0, 0.0, 0.0), 'scale': (1.0, 1.0, 1.0)}
REST_SCALE = 0.001   # a part hidden at rest: too small to see, and never 0 (a node scaled to 0 can't be turned)


# -- easing ----------------------------------------------------------------------------------------------------
def linear(u):
    return u


def inout(u):
    return u * u * (3 - 2 * u)


def out(u):
    return 1 - (1 - u) ** 3


def in_(u):
    return u ** 3


def out_back(u, s=1.9):
    u -= 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def in_back(u, s=1.7):
    return (s + 1) * u ** 3 - s * u ** 2


def out_bounce(u):
    n, d = 7.5625, 2.75
    if u < 1 / d:
        return n * u * u
    if u < 2 / d:
        u -= 1.5 / d
        return n * u * u + 0.75
    if u < 2.5 / d:
        u -= 2.25 / d
        return n * u * u + 0.9375
    u -= 2.625 / d
    return n * u * u + 0.984375


def out_elastic(u):
    if u in (0, 1):
        return u
    return 2 ** (-10 * u) * math.sin((u * 10 - 0.75) * (2 * math.pi / 3)) + 1


EASE = {'linear': linear, 'inout': inout, 'out': out, 'in': in_, 'out_back': out_back, 'in_back': in_back,
        'bounce': out_bounce, 'elastic': out_elastic}


def _vec(v):
    return tuple(float(x) for x in v)


class Clip:
    def __init__(self, model, name, length):
        self.model, self.name, self.length = model, name, float(length)
        self.layers = defaultdict(list)   # (part, channel) -> [(t0, t1, fn(u) -> delta, hold)]
        self.steps = defaultdict(list)    # (part, channel) -> [(t, value)]

    # -- the two kinds of layer ------------------------------------------------------------------------------
    def tween(self, part, channel, t0, dur, delta, ease='inout'):
        """Moves by delta over dur from t0 and holds it there (a later tween can move it back)."""
        e = EASE[ease] if isinstance(ease, str) else ease
        d = _vec(delta)
        self.layers[(part, channel)].append((t0, t0 + dur, lambda u: tuple(c * e(u) for c in d), True))
        return t0 + dur

    def curve(self, part, channel, t0, dur, fn):
        """Adds fn(u) for u from 0 to 1 over dur from t0, and nothing outside it (fn should be 0 at both ends)."""
        self.layers[(part, channel)].append((t0, t0 + dur, lambda u: _vec(fn(u)), False))
        return t0 + dur

    def step(self, part, channel, t, value):
        """A held keyframe: the channel jumps to value at t (rest values elsewhere unless stepped)."""
        self.steps[(part, channel)].append((t, _vec(value)))

    # -- moves ---------------------------------------------------------------------------------------------------
    def hop(self, part, t0, dur=0.6, height=6.0, squash=0.18, spin=None, lean=None):
        """A jump: crouch, spring up, land, squash and settle. spin=(x, y, z) degrees turned in the air."""
        crouch, air, land = 0.18 * dur, 0.5 * dur, 0.32 * dur
        k = squash
        self.curve(part, 'scale', t0, crouch, lambda u: (k * 0.6 * math.sin(math.pi * u), -k * math.sin(math.pi * u), k * 0.6 * math.sin(math.pi * u)))
        self.curve(part, 'scale', t0 + crouch, air * 0.35, lambda u: (-k * 0.4 * math.sin(math.pi * u), k * 0.7 * math.sin(math.pi * u), -k * 0.4 * math.sin(math.pi * u)))
        self.curve(part, 'position', t0 + crouch, air, lambda u: (0, height * 4 * u * (1 - u), 0))
        tl = t0 + crouch + air
        self.curve(part, 'scale', tl, land, lambda u: tuple(v * math.sin(math.pi * u) * (1 - u) ** 0.5 * 1.6 for v in (k * 0.6, -k, k * 0.6)))
        if spin:
            # whole turns, held: the track ends on a multiple of 360, which is the rest pose (see tracks())
            self.tween(part, 'rotation', t0 + crouch, air, spin)
        if lean:
            self.curve(part, 'rotation', t0, dur, lambda u: tuple(l * math.sin(math.pi * u) for l in lean))
        return t0 + dur

    def pop_out(self, part, t0, dur, offset, spin=(0, 360, 0), rise=2.0):
        """Something hidden at rest (a coin, a heart, a note) popping out: it rests at almost nothing (Part.rest_scale,
        set here) with its pivot inside the card, so the card's framing doesn't change; it goes out to offset while
        still too small to see, appears with an overshoot, rises by rise turning by spin (whole turns), shrinks away
        and goes home. Several pop_outs of one part must not overlap in time."""
        part.rest_scale = REST_SCALE
        o, grow = _vec(offset), 1 - REST_SCALE

        def place(u):
            if u < 0.15:
                return tuple(c * out(u / 0.15) for c in o)
            if u < 0.9:
                lift = rise * inout((u - 0.15) / 0.75)
                return (o[0], o[1] + lift, o[2])
            k = 1 - (u - 0.9) / 0.1
            return (o[0] * k, (o[1] + rise) * k, o[2] * k)

        def size(u):
            if u < 0.15 or u >= 0.85:
                return (0.0,) * 3
            if u < 0.35:
                return (grow * out_back((u - 0.15) / 0.2),) * 3
            return (grow * (1 - max(0.0, (u - 0.7) / 0.15)),) * 3
        self.curve(part, 'position', t0, dur, place)
        self.curve(part, 'scale', t0, dur, size)
        if spin and any(spin):
            self.tween(part, 'rotation', t0 + 0.15 * dur, 0.75 * dur, spin, ease='inout')
        return t0 + dur

    def press(self, part, t0, depth=0.6, dur=0.2, axis=(0, -1, 0)):
        """A button pressed and let go."""
        a = _vec(axis)
        self.curve(part, 'position', t0, dur, lambda u: tuple(c * depth * math.sin(math.pi * u) for c in a))
        return t0 + dur

    def presses(self, part, times, **kw):
        for t in times:
            self.press(part, t, **kw)

    def wiggle(self, part, t0, dur, amp=(0, 0, 8), cycles=3.0):
        """A decaying wobble about the pivot."""
        a = _vec(amp)
        self.curve(part, 'rotation', t0, dur, lambda u: tuple(c * math.sin(2 * math.pi * cycles * u) * (1 - u) for c in a))
        return t0 + dur

    def shake(self, part, t0, dur, amp=(0.4, 0, 0), cycles=6.0):
        a = _vec(amp)
        self.curve(part, 'position', t0, dur, lambda u: tuple(c * math.sin(2 * math.pi * cycles * u) * (1 - u) for c in a))
        return t0 + dur

    def squash(self, part, t0, amount=0.16, dur=0.45):
        """An impact: flattened at once, then springing back past rest and settling."""
        k = amount
        def fn(u):
            s = math.cos(3 * math.pi * u) * (1 - u) ** 1.5 if u > 0 else 1
            return (k * 0.6 * s, -k * s, k * 0.6 * s)
        self.curve(part, 'scale', t0, dur, fn)
        return t0 + dur

    def pop(self, part, t0, dur, offset, spin=(0, 0, 0), hang=0.15):
        """Out to offset and back again: up fast, a moment's hang, down faster; spin (whole turns) turns it on the
        way. The turn is held, not dropped, when it ends: dropping 360 degrees to 0 would unwind it in one frame."""
        o, s = _vec(offset), _vec(spin)
        up, hold = 0.42 * dur, hang * dur
        down = dur - up - hold
        self.curve(part, 'position', t0, up + hold, lambda u: tuple(c * out(min(1, u * (up + hold) / up)) for c in o))
        self.curve(part, 'position', t0 + up + hold, down, lambda u: tuple(c * (1 - in_(u)) for c in o))
        if any(s):
            self.tween(part, 'rotation', t0, dur, s)
        return t0 + dur

    def turn(self, part, t0, dur, angles, ease='inout'):
        """Whole turns (multiples of 360 degrees) about the pivot: the pose after it is the one before it."""
        return self.tween(part, 'rotation', t0, dur, angles, ease)

    def swing(self, part, t0, dur, angles, hold=0.0, ease_out='out_back', ease_back='inout'):
        """Opens to angles (a lid, a door), holds, and closes again."""
        a = _vec(angles)
        half = (dur - hold) / 2
        eo, eb = EASE[ease_out], EASE[ease_back]
        def fn(u):
            t = u * dur
            if t < half:
                return tuple(c * eo(t / half) for c in a)
            if t < half + hold:
                return a
            return tuple(c * (1 - eb((t - half - hold) / half)) for c in a)
        self.curve(part, 'rotation', t0, dur, fn)
        return t0 + dur

    def slide(self, part, t0, dur, offset, hold=0.0, ease_out='out', ease_back='inout'):
        """Out to offset (a tray, a drawer), holds, and back in."""
        o = _vec(offset)
        half = (dur - hold) / 2
        eo, eb = EASE[ease_out], EASE[ease_back]
        def fn(u):
            t = u * dur
            if t < half:
                return tuple(c * eo(t / half) for c in o)
            if t < half + hold:
                return o
            return tuple(c * (1 - eb((t - half - hold) / half)) for c in o)
        self.curve(part, 'position', t0, dur, fn)
        return t0 + dur

    def path(self, part, t0, dur, points, channel='position'):
        """Through points (offsets) in order, linearly, starting and ending at rest."""
        pts = [(0.0, 0.0, 0.0)] + [_vec(p) for p in points] + [(0.0, 0.0, 0.0)]
        n = len(pts) - 1
        def fn(u):
            f = min(n - 1e-9, u * n)
            i = int(f)
            v = inout(f - i)
            return tuple(pts[i][k] + (pts[i + 1][k] - pts[i][k]) * v for k in range(3))
        self.curve(part, channel, t0, dur, fn)
        return t0 + dur

    def show(self, part, spans, offset):
        """Held jumps: the part moves by offset during each (t_on, t_off) span (lights and sprites hidden at rest)."""
        for on, off in spans:
            self.step(part, 'position', on, offset)
            self.step(part, 'position', off, (0, 0, 0))

    def flash(self, part, spans):
        """Held scale: the part shows only during each (t_on, t_off) span (at rest it shows: give it spans covering
        the times it should hide instead, via hide())."""
        for on, off in spans:
            self.step(part, 'scale', on, (1, 1, 1))
            self.step(part, 'scale', off, (0, 0, 0))

    def hide(self, part, spans):
        """The part is scaled to nothing during each (t_on, t_off) span."""
        for on, off in spans:
            self.step(part, 'scale', on, (0, 0, 0))
            self.step(part, 'scale', off, (1, 1, 1))

    # -- sampling ------------------------------------------------------------------------------------------------
    def value(self, part, channel, t):
        """The channel's value at t: its last held key by then, or its moves' sum; rest where it has neither."""
        keys = self.steps.get((part, channel))
        if keys:
            v = REST[channel]
            for kt, kv in sorted(keys, key=lambda k: k[0]):
                if kt > t + 1e-9:
                    break
                v = kv
            return v
        layers = self.layers.get((part, channel))
        return self._value(layers, channel, t) if layers else REST[channel]

    def _value(self, layers, channel, t):
        v = [0.0, 0.0, 0.0]
        for t0, t1, fn, hold in layers:
            if t < t0:
                continue
            if t > t1:
                if not hold:
                    continue
                d = fn(1.0)
            else:
                d = fn((t - t0) / (t1 - t0) if t1 > t0 else 1.0)
            for i in range(3):
                v[i] += d[i]
        if channel == 'scale':
            v = [1 + c for c in v]
        return tuple(v)

    def _thin(self, samples, tol):
        if len(samples) <= 2:
            return samples
        keep = [samples[0]]
        i = 0
        while i < len(samples) - 1:
            j = i + 1
            while j + 1 < len(samples):
                (ta, va), (tb, vb) = samples[i], samples[j + 1]
                ok = True
                for tm, vm in samples[i + 1:j + 1]:
                    f = (tm - ta) / (tb - ta)
                    if any(abs(va[k] + (vb[k] - va[k]) * f - vm[k]) > tol for k in range(len(va))):
                        ok = False
                        break
                if not ok:
                    break
                j += 1
            keep.append(samples[j])
            i = j
        return keep

    def tracks(self):
        """{(part, channel): [(time, value, interpolation)]}, every track at rest at its ends."""
        out = {}
        n = round(self.length * FPS)
        for (part, channel), layers in self.layers.items():
            if (part, channel) in self.steps:
                raise ValueError(f'{part.name}.{channel} has both held and smooth keys')
            samples = [(i / FPS, self._value(layers, channel, i / FPS)) for i in range(n + 1)]
            rest = (1.0, 1.0, 1.0) if channel == 'scale' else (0.0, 0.0, 0.0)
            end = rest
            if channel == 'rotation':
                # whole turns end on a multiple of 360 degrees, the same pose as rest
                end = tuple(360.0 * round(v / 360.0) for v in samples[-1][1])
            samples[0], samples[-1] = (0.0, rest), (self.length, end)
            out[(part, channel)] = [(t, v, 'linear') for t, v in self._thin(samples, TOLERANCE[channel])]
        for (part, channel), keys in self.steps.items():
            rest = (1.0, 1.0, 1.0) if channel == 'scale' else (0.0, 0.0, 0.0)
            keys = sorted(keys, key=lambda k: k[0])
            if not keys or keys[0][0] > 0:
                keys.insert(0, (0.0, rest))
            if keys[-1][0] < self.length:
                keys.append((self.length, rest))
            out[(part, channel)] = [(t, v, 'step') for t, v in keys]
        return out

    def bbmodel(self):
        from .model import uid
        animators = {}
        for (part, channel), keys in sorted(self.tracks().items(), key=lambda kv: (kv[0][0].name, kv[0][1])):
            if part.virtual:
                continue
            a = animators.setdefault(part.uuid, {'name': part.name, 'type': 'bone', 'rotation_global': False,
                                                 'quaternion_interpolation': False, 'keyframes': []})
            if channel == 'scale' and part.rest_scale is not None:
                # Blockbench's groups have no scale at rest: its keys say the whole scale (rest plus the moves)
                keys = [(t, tuple(part.rest_scale + c - 1 for c in v), interp) for t, v, interp in keys]
            for i, (t, v, interp) in enumerate(keys):
                a['keyframes'].append({
                    'channel': channel,
                    'data_points': [{'x': _num(v[0]), 'y': _num(v[1]), 'z': _num(v[2])}],
                    'uuid': uid(self.model.id, self.name, part.name, channel, i),
                    'time': round(t, 4), 'color': -1, 'interpolation': interp})
        return {'uuid': uid(self.model.id, 'clip', self.name), 'name': self.name, 'loop': 'loop', 'override': False,
                'length': self.length, 'snapping': FPS, 'selected': False, 'anim_time_update': '',
                'blend_weight': '', 'start_delay': '', 'loop_delay': '', 'animators': animators}


def _num(x):
    r = round(x, 4)
    if r == int(r):
        return str(int(r))
    return repr(r)
