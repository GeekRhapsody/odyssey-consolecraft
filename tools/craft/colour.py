"""Colours: sRGB hex, and hue-shifted ramps in the manner of pixel art (shadows cooler, highlights warmer)."""
import colorsys

NAMED = {
    'black': '#141418', 'white': '#ECECEC', 'grey': '#8A8C90', 'red': '#D0342C', 'green': '#3AA64A',
    'blue': '#2F5FD0', 'yellow': '#F2C230', 'orange': '#EE7A1E', 'purple': '#7A4AB8', 'pink': '#E86AA6',
    'cyan': '#3EC6D8', 'brown': '#7A4E2C', 'gold': '#E2B33C', 'silver': '#B8BCC4', 'cream': '#E8DFC8',
    'beige': '#D8CCAE', 'navy': '#1E2A5A', 'teal': '#1F8A8A', 'lime': '#9AD03A', 'wood': '#7A4A26',
    'glass': '#1C2430', 'led': '#FF3B2F', 'ledgreen': '#4CFF5A', 'ledblue': '#4AA8FF', 'ledamber': '#FFB028',
}


def rgb(c):
    """A colour as an (r, g, b) tuple of 0-255 ints, from '#RRGGBB', a name in NAMED, or a tuple."""
    if isinstance(c, tuple):
        return tuple(int(v) for v in c[:3])
    c = NAMED.get(c, c)
    if not (isinstance(c, str) and c.startswith('#') and len(c) == 7):
        raise ValueError(f'not a colour: {c!r}')
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(c, k):
    """The colour k steps along its ramp: k < 0 darker and cooler, k > 0 lighter and warmer (k may be fractional)."""
    r, g, b = (v / 255 for v in rgb(c))
    if k == 0:
        return rgb(c)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if k < 0:
        n = -k
        v = v * (0.84 ** n)
        target = 0.66  # blue
        s = min(1.0, s + 0.05 * n) if s > 0.06 else s
        tint = 0.035 * n
    else:
        n = k
        v = 1 - (1 - v) * (0.78 ** n)
        target = 0.14  # warm yellow
        s = s * (0.9 ** n)
        tint = 0.025 * n
    if s > 0.06:
        d = ((target - h + 0.5) % 1.0) - 0.5
        h = (h + max(-0.012 * n, min(0.012 * n, d))) % 1.0
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    out = (r * 255, g * 255, b * 255)
    if s <= 0.06:
        # Greys take a faint blue in shadow and a faint warmth in light, so they don't look dead.
        tc = (90, 110, 170) if k < 0 else (255, 230, 170)
        out = tuple(o + (t - o) * min(0.5, tint) for o, t in zip(out, tc))
    return tuple(max(0, min(255, round(v))) for v in out)


def hexof(c):
    r, g, b = rgb(c)
    return f'#{r:02X}{g:02X}{b:02X}'
