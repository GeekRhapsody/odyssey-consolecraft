"""Painting a box's faces in pixel art, and packing every face into one texture atlas.

Each face is painted on its own canvas, seen from outside the box: x runs left to right and y top to bottom as you look
at it (a top face with the box's front at its bottom edge, a bottom face with the front at its top edge). Coordinates
may be negative, counting from the far edge (-1 is the last column), and 'c' centres a run. Colours are '#RRGGBB',
a name in colour.NAMED, 'base' (the box's own colour) or 'base+1' / 'base-2' (steps along its ramp), or (colour, k).
"""
import random

from PIL import Image

from . import font
from .colour import rgb, shade

# How much lighter or darker each side of a box is painted than its colour, before the theme's lights.
FACE_TINT = {'top': 0.6, 'front': 0.0, 'left': -0.2, 'right': -0.2, 'back': -0.6, 'bottom': -1.6}

# The 1-pixel rim round a face, (top, left, right, bottom) steps: light from the top left and the front, so convex
# edges facing it catch the light and those facing away fall into shadow.
RIM = {
    'front': (1.0, 0.5, -0.6, -1.0),
    'back': (0.6, -0.6, -0.6, -1.0),
    'right': (1.0, 0.5, -0.6, -1.0),
    'left': (1.0, -0.6, 0.5, -1.0),
    'top': (-0.6, 0.5, -0.6, 1.0),
    'bottom': (-1.0, -1.0, -1.0, -1.0),
}


class Canvas:
    """One face's pixels."""

    def __init__(self, w, h, base, face):
        self.w, self.h, self.face = w, h, face
        self.base = rgb(base)
        self.px = [[self.base] * w for _ in range(h)]

    # -- colour and coordinates -------------------------------------------------------------------------------
    def col(self, c):
        if isinstance(c, tuple) and len(c) == 2 and not isinstance(c[0], int):
            return shade(self.col(c[0]), c[1])
        if isinstance(c, str) and c.startswith('base'):
            k = float(c[4:]) if len(c) > 4 else 0.0
            return shade(self.base, k)
        return rgb(c)

    def X(self, x, w=1):
        if x == 'c':
            return (self.w - w) // 2
        return x if x >= 0 else self.w + x

    def Y(self, y, h=1):
        if y == 'c':
            return (self.h - h) // 2
        return y if y >= 0 else self.h + y

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c if isinstance(c, tuple) and len(c) == 3 and isinstance(c[0], int) else self.col(c)

    def get(self, x, y):
        return self.px[max(0, min(self.h - 1, y))][max(0, min(self.w - 1, x))]

    # -- primitives ------------------------------------------------------------------------------------------
    def fill(self, c):
        c = self.col(c)
        self.px = [[c] * self.w for _ in range(self.h)]

    def rect(self, x, y, w, h, c):
        x, y, c = self.X(x, w), self.Y(y, h), self.col(c)
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, c)

    def frame(self, x, y, w, h, c):
        x, y = self.X(x, w), self.Y(y, h)
        self.rect(x, y, w, 1, c)
        self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c)
        self.rect(x + w - 1, y, 1, h, c)

    def text(self, x, y, s, c, tiny=False):
        w = font.measure(s, tiny)
        x, y, c = self.X(x, w), self.Y(y, 3 if tiny else 5), self.col(c)
        for dx, dy in font.pixels(s, tiny):
            self.put(x + dx, y + dy, c)

    def sprite(self, x, y, rows, pal):
        w, h = max(len(r) for r in rows), len(rows)
        x, y = self.X(x, w), self.Y(y, h)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in pal:
                    self.put(x + dx, y + dy, self.col(pal[ch]))

    def disc(self, cx, cy, r, c):
        """A filled pixel circle of radius r round (cx, cy), which may be on half pixels."""
        c = self.col(c)
        for yy in range(int(cy - r) - 1, int(cy + r) + 2):
            for xx in range(int(cx - r) - 1, int(cx + r) + 2):
                if (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= r * r:
                    self.put(xx, yy, c)

    def rim(self, steps):
        if self.w < 3 or self.h < 3:
            return
        top, left, right, bottom = steps
        for x in range(self.w):
            self.px[0][x] = shade(self.px[0][x], top)
        for y in range(1, self.h):
            self.px[y][0] = shade(self.px[y][0], left)
            self.px[y][self.w - 1] = shade(self.px[y][self.w - 1], right)
        for x in range(self.w):
            self.px[self.h - 1][x] = shade(self.px[self.h - 1][x], bottom)


# -- paint operations (each returns a callable that paints a canvas) -------------------------------------------
def R(x, y, w, h, c):
    """A filled rectangle."""
    return lambda cv: cv.rect(x, y, w, h, c)


def F(x, y, w, h, c):
    """A rectangle's outline."""
    return lambda cv: cv.frame(x, y, w, h, c)


def P(x, y, c):
    """One pixel."""
    return lambda cv: cv.rect(x, y, 1, 1, c)


def H(x, y, w, c):
    return lambda cv: cv.rect(x, y, w, 1, c)


def V(x, y, h, c):
    return lambda cv: cv.rect(x, y, 1, h, c)


def T(x, y, s, c, tiny=False):
    """Text in the 3x5 font (or the 2x3 one)."""
    return lambda cv: cv.text(x, y, s, c, tiny)


def S(x, y, rows, pal):
    """A sprite: rows of characters, each looked up in pal (characters not in it are transparent)."""
    return lambda cv: cv.sprite(x, y, rows, pal)


def C(cx, cy, r, c):
    """A filled circle."""
    return lambda cv: cv.disc(cx, cy, r, c)


def FILL(c):
    return lambda cv: cv.fill(c)


def VENTS(x, y, w, h, c, period=2, vertical=False):
    """Slots: a line of c every period pixels."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        if vertical:
            for i in range(0, w, period):
                cv.rect(X + i, Y, 1, h, c)
        else:
            for i in range(0, h, period):
                cv.rect(X, Y + i, w, 1, c)
    return paint


def DOTS(x, y, w, h, c, period=2):
    """A speaker grille's holes."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        for j in range(0, h, period):
            for i in range(0, w, period):
                cv.put(X + i, Y + j, cv.col(c))
    return paint


def BTN(x, y, c, size=2):
    """A round-ish button: its colour, a highlight at its top left and a shadow at its bottom right."""
    def paint(cv):
        X, Y = cv.X(x, size), cv.Y(y, size)
        col = cv.col(c)
        cv.rect(X, Y, size, size, col)
        if size >= 2:
            cv.put(X, Y, shade(col, 1.2))
            cv.put(X + size - 1, Y + size - 1, shade(col, -1.2))
        if size >= 3:
            cv.put(X + size - 1, Y, col)
            cv.put(X, Y + size - 1, col)
            for corner in ((X, Y), (X + size - 1, Y), (X, Y + size - 1), (X + size - 1, Y + size - 1)):
                cv.put(*corner, shade(cv.get(*corner), -0.4))
    return paint


def DPAD(x, y, c='#2A2A30', size=5):
    """A plus-shaped D-pad, size pixels across (odd)."""
    def paint(cv):
        X, Y = cv.X(x, size), cv.Y(y, size)
        col = cv.col(c)
        arm = size // 3 if size >= 5 else 1
        mid = (size - arm) // 2
        cv.rect(X + mid, Y, arm, size, col)
        cv.rect(X, Y + mid, size, arm, col)
        cv.put(X + mid, Y, shade(col, 1.5))
        cv.put(X, Y + mid, shade(col, 1.5))
        cv.put(X + mid + arm - 1, Y + size - 1, shade(col, -1))
        cv.put(X + size - 1, Y + mid + arm - 1, shade(col, -1))
    return paint


def SLOT(x, y, w, h, c='#0C0C10'):
    """A dark opening with a lighter lip under it."""
    def paint(cv):
        cv.rect(x, y, w, h, c)
        X, Y = cv.X(x, w), cv.Y(y, h)
        cv.rect(X, Y + h, w, 1, 'base+1')
    return paint


def LED(x, y, c='led', w=1, h=1):
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        cv.rect(X, Y, w, h, c)
        cv.put(X, Y, shade(cv.col(c), 1.5))
    return paint


def GRAD(x, y, w, h, c1, c2, steps=4, vertical=True):
    """Bands from c1 to c2."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        a, b = cv.col(c1), cv.col(c2)
        n = h if vertical else w
        for i in range(n):
            t = min(steps - 1, i * steps // max(1, n)) / max(1, steps - 1)
            col = tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))
            if vertical:
                cv.rect(X, Y + i, w, 1, col)
            else:
                cv.rect(X + i, Y, 1, h, col)
    return paint


def WOOD(x, y, w, h, c='wood'):
    """Wood grain: long streaks of the wood's darker and lighter shades."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        base = cv.col(c)
        cv.rect(X, Y, w, h, base)
        for j in range(h):
            k = (-0.7 if j % 3 == 1 else (0.4 if j % 5 == 0 else 0))
            if k:
                for i in range(w):
                    if (i * 7 + j * 13) % 11 > 2:
                        cv.put(X + i, Y + j, shade(base, k))
    return paint


def STRIPES(x, y, w, colours, h=1):
    """Horizontal bands of colours, each h pixels high."""
    def paint(cv):
        X = cv.X(x, w)
        Y = cv.Y(y, h * len(colours))
        for i, c in enumerate(colours):
            cv.rect(X, Y + i * h, w, h, c)
    return paint


def KEYS(x, y, w, h, key='#D8D8D0', gap='#2A2A2A', pitch=2, rows=None, stagger=True):
    """A keyboard's keys seen from above: a grid of key pixels with gaps between, rows staggered like a real one."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        cv.rect(X, Y, w, h, gap)
        kc = cv.col(key)
        n = rows or max(1, h // pitch)
        for r in range(n):
            off = (r % 2) if stagger else 0
            for i in range(off, w - 1 + off, pitch):
                if i < w:
                    cv.put(X + i, Y + r * pitch, kc)
                    if pitch > 2 and i + 1 < w:
                        cv.put(X + i + 1, Y + r * pitch, kc)
                    if pitch > 2:
                        cv.put(X + i, Y + r * pitch + 1, shade(kc, -1))
        # the space bar
        sb = max(2, w // 3)
        cv.rect(X + (w - sb) // 2, Y + h - 1, sb, 1, kc)
    return paint


def DIAG(x, y, n, c, rising=True):
    """A diagonal line of n pixels from (x, y), going up to the right (rising) or down to the right."""
    def paint(cv):
        X, Y = cv.X(x), cv.Y(y)
        for i in range(n):
            cv.put(X + i, Y - i if rising else Y + i, cv.col(c))
    return paint


def LABEL(x, y, w, h, bg='#F0E8D0', art=('#3050C0', '#F0C030', '#3A9A40'), title='#202028'):
    """A game's label: a picture (a sky, a sun, a hill) over two lines of title."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        cv.rect(X, Y, w, h, bg)
        pw, ph = w - 2, max(2, (h * 2) // 3 - 1)
        cv.rect(X + 1, Y + 1, pw, ph, art[0])
        if pw >= 4 and ph >= 3:
            cv.disc(X + 1 + pw * 0.7, Y + 1 + ph * 0.38, max(0.8, min(pw, ph) * 0.2), art[1])
            for i in range(pw):
                hill = int(max(0, ph * 0.45 - abs(i - pw * 0.3) * 0.5))
                if hill:
                    cv.rect(X + 1 + i, Y + 1 + ph - hill, 1, hill, art[2])
        ty = Y + ph + 2
        if ty < Y + h:
            cv.rect(X + 1, ty, max(1, pw * 2 // 3), 1, title)
        if ty + 2 < Y + h:
            cv.rect(X + 1, ty + 2, max(1, pw // 2), 1, shade(cv.col(title), 2.5))
    return paint


def SCREEN(x, y, w, h, scene='off', **kw):
    """A screen's picture (see SCENES). It plays while the card is focused (craft.video) if its scene moves."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        SCENES[scene](cv, X, Y, w, h, **kw)
        from . import video
        video.register(cv, X, Y, w, h, scene_painter(SCENES[scene], w, h, kw, scene in MOVING))
    return paint


def PICTURE(x, y, w, h, picture, corners=None):
    """A display's picture, picture(x, y, w, h) giving its paint ops: a screen that plays while the card is focused
    (craft.video) if pictures come and go over it or the picture moves. corners: a colour for the glass's corner
    pixels, which round a tube's picture off."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        for op in picture(X, Y, w, h):
            op(cv)
        from . import video
        video.register(cv, X, Y, w, h, picture_painter(picture, w, h), corners)
        if corners:
            for cx, cy in ((X, Y), (X + w - 1, Y), (X, Y + h - 1), (X + w - 1, Y + h - 1)):
                cv.put(cx, cy, cv.col(corners))
    return paint


def scene_painter(scene, w, h, kw, moves):
    def painter(cv, t, length):
        scene(cv, 0, 0, w, h, t=t, length=length, **kw)
    painter.moves = moves
    return painter


def picture_painter(picture, w, h):
    moves = getattr(picture, 'moves', False)

    def painter(cv, t, length):
        for op in (picture(0, 0, w, h, t=t, length=length) if moves else picture(0, 0, w, h)):
            op(cv)
    painter.moves = moves
    return painter


def _shift(t, length, period, speed=4.0):
    from .video import loop_shift
    return loop_shift(t, length, period, speed)


def _on(t, length, period=1.0):
    from .video import blink
    return blink(t, length, period)


# -- screens ------------------------------------------------------------------------------------------------------
# Each takes t and length (seconds into a clip of length seconds; length 0 is at rest, the picture its face shows),
# and those in MOVING change while a clip plays, ending where they began.
def _scene_off(cv, x, y, w, h, glass='#10161E', **_):
    """A screen switched off: dark glass with a streak of reflected light across its top left."""
    cv.rect(x, y, w, h, glass)
    g = cv.col(glass)
    for i in range(min(w, h) // 2):
        cv.put(x + 1 + i, y + i, shade(g, 1.6))


def _hill(i, w, centre, top, slope, s):
    """A hill's height over column i of a world scrolled s pixels on, its tops a period apart, the first at centre;
    the period is never less than the screen's width, so at rest there's the one hill the still picture has."""
    period = max(w, 2 * int(top / slope) + 4)
    d = (i + s - centre + period // 2) % period - period // 2
    return int(max(0, top - abs(d) * slope)), period


def _scene_lcd(cv, x, y, w, h, pal=('#0F380F', '#306230', '#8BAC0F', '#9BBC0F'), t=0.0, length=0.0, **_):
    """A four-shade LCD: a pale sky, a hill, the ground and a cloud; while it plays, the hill and the ground go by and
    the cloud drifts after them more slowly."""
    d, m, l, b = pal
    cv.rect(x, y, w, h, b)
    gy = y + h - max(2, h // 4)
    cv.rect(x, gy, w, y + h - gy, m)
    cv.rect(x, gy, w, 1, d)
    _, period = _hill(0, w, w * 2 // 3, h // 3, 0.6, 0)
    s = _shift(t, length, period)
    for i in range(w):
        hill, _ = _hill(i, w, w * 2 // 3, h // 3, 0.6, s)
        if hill:
            cv.rect(x + i, gy - hill, 1, hill, l)
    if w > 8:
        c = _shift(t, length, w, 2.0)
        for dx, dy in ((0, 1), (1, 1), (2, 1), (1, 0), (2, 0)):
            cv.put(x + (2 + dx - c) % w, y + 1 + dy, cv.col(l))


def _scene_sky(cv, x, y, w, h, sky=('#5C94FC', '#7CB0FF'), ground='#C84C0C', grass='#3CB043', sun='#FFE070', t=0.0,
               length=0.0, **_):
    """A side-scroller: a sky, hills, a ground of bricks; while it plays, the hills, the ground and the block go by,
    the cloud drifts after them more slowly and the sun stays."""
    s1, s2 = sky
    for j in range(h):
        cv.rect(x, y + j, w, 1, s1 if j < h // 2 else s2)
    gy = y + h - max(2, h // 4)
    _, period = _hill(0, w, w // 3, h // 3, 0.7, 0)
    s = _shift(t, length, period)
    for i in range(w):
        hill, _ = _hill(i, w, w // 3, h // 3, 0.7, s)
        if hill:
            cv.rect(x + i, gy - hill, 1, hill, ('#2E8B3A', 0))
    cv.rect(x, gy, w, y + h - gy, ground)
    cv.rect(x, gy, w, 1, grass)
    for j in range(gy + 2, y + h, 2):
        for i in range(x + ((j % 4 == 0) * 2 - s) % 4, x + w, 4):
            cv.put(i, j, shade(cv.col(ground), -1.2))
    if w >= 10 and h >= 8:
        cv.disc(x + w - 3.5, y + 3.5, 1.6, sun)
        c = _shift(t, length, w, 2.0)
        for dx, dy, n in ((1, 3, 4), (0, 4, 6)):
            for k in range(n):
                cv.put(x + (2 + dx + k - c) % w, y + dy, cv.col('#FFFFFF'))
    if w >= 12:
        # put(), not rect(): a block sliding off the left is at negative columns, which rect() counts from the right
        for bx in ((w // 2 - s) % period, (w // 2 - s) % period - period):
            for k in range(3):
                cv.put(x + bx + k, gy - 5, cv.col('#F8B800'))
            cv.put(x + bx + 1, gy - 6, cv.col('#FFE070'))


def _scene_space(cv, x, y, w, h, bg='#05060E', star='#FFFFFF', planet='#C05AE0', t=0.0, length=0.0, **_):
    """Space: a scatter of stars and a planet; while it plays, the stars drift by and twinkle."""
    cv.rect(x, y, w, h, bg)
    # a seeded scatter (the same stars every build): a stepped hash lines them up in diagonals at some sizes
    rnd = random.Random(w * 1000 + h)
    s = _shift(t, length, w, 2.0)
    flip = not _on(t, length, 0.8)
    for i in range(w * h // 9):
        sx, sy = rnd.randrange(w), rnd.randrange(h)
        bright = (i % 3 != 0) != (flip and i % 2 == 0)
        cv.put(x + (sx - s) % w, y + sy, star if bright else shade(cv.col(star), -2))
    if w >= 10 and h >= 8:
        cv.disc(x + w * 0.75, y + h * 0.35, min(w, h) * 0.18, planet)
        cv.disc(x + w * 0.75 - 0.8, y + h * 0.35 - 0.8, min(w, h) * 0.08, shade(cv.col(planet), 1.5))


def _scene_text(cv, x, y, w, h, bg='#2030A0', fg='#A0B0FF', lines=('READY.',), border=None, t=0.0, length=0.0, **_):
    """A computer's text screen: a border, then lines of text and a cursor, which blinks while it plays."""
    if border:
        cv.rect(x, y, w, h, border)
        x, y, w, h = x + 1, y + 1, w - 2, h - 2
    cv.rect(x, y, w, h, bg)
    ty = y + 1
    for line in lines:
        if ty + 5 > y + h:
            break
        cv.text(x + 1, ty, line[: max(0, (w - 1) // 4)], fg)
        ty += 6
    if ty + 4 <= y + h and _on(t, length):
        cv.rect(x + 1, ty, 3, 4, fg)


def _scene_desktop(cv, x, y, w, h, bg='#108080', bar='#C0C0C0', icon='#FFFFFF', **_):
    cv.rect(x, y, w, h, bg)
    cv.rect(x, y + h - 2, w, 2, bar)
    cv.rect(x + 1, y + h - 2, 3, 1, '#208020')
    for j in range(2, h - 4, 5):
        cv.rect(x + 2, y + j, 3, 3, icon)
        cv.put(x + 3, y + j + 1, '#FFD040')
    if w >= 14 and h >= 10:
        wx, wy = x + w // 3, y + 2
        cv.rect(wx, wy, w // 2, h // 2, '#D0D0D0')
        cv.rect(wx, wy, w // 2, 1, '#102080')


def _scene_title(cv, x, y, w, h, bg=('#200850', '#6020A0'), title='PLAY', fg='#FFE040', t=0.0, length=0.0, **_):
    """A game's title screen: its name over two bands, and a dotted line under it that blinks while it plays."""
    for j in range(h):
        cv.rect(x, y + j, w, 1, bg[0] if j < h // 2 else bg[1])
    tw = font.measure(title)
    if tw <= w - 2 and h >= 7:
        cv.text(x + (w - tw) // 2, y + (h - 5) // 2, title, fg)
    if _on(t, length, 0.8):
        for i in range(0, w, 3):
            cv.put(x + i, y + h - 2, shade(cv.col(fg), -1))


def _scene_vector(cv, x, y, w, h, t=0.0, length=0.0, **_):
    """A vector monitor: black, with bright lines; while it plays, the mountains along its foot go by."""
    cv.rect(x, y, w, h, '#020204')
    s = _shift(t, length, w, 3.0)
    for i in range(w):
        k = (i + s) % w
        cv.put(x + i, y + h - 2 - (k * 3 // max(1, w)) % 2, '#E0F0FF')
    for i in range(min(w, h) // 2):
        cv.put(x + w // 2 - i, y + h // 3 + i // 2, '#E0F0FF')
        cv.put(x + w // 2 + i, y + h // 3 + i // 2, '#E0F0FF')


SCENES = {
    'off': _scene_off, 'lcd': _scene_lcd, 'sky': _scene_sky, 'space': _scene_space, 'text': _scene_text,
    'desktop': _scene_desktop, 'title': _scene_title, 'vector': _scene_vector,
}
MOVING = {'lcd', 'sky', 'space', 'text', 'title', 'vector'}


SPRITES = {
    'hero': ['.###.', '#####', '#.#.#', '#####', '.#.#.'],
    'ship': ['..#..', '.###.', '##.##', '#####', '#.#.#'],
    'ghost': ['.###.', '#####', '#.#.#', '#####', '#.#.#'],
    'star': ['..#..', '.###.', '#####', '.###.', '.#.#.'],
    'heart': ['.#.#.', '#####', '#####', '.###.', '..#..'],
    'coin': ['.##.', '#..#', '#..#', '.##.'],
    'note': ['..##', '..#.', '..#.', '###.', '##..'],
    'ball': ['.##.', '####', '####', '.##.'],
}


# -- the atlas -------------------------------------------------------------------------------------------------
class Region:
    def __init__(self, w, h, gutter=1):
        self.w, self.h, self.g = w, h, gutter
        self.x = self.y = 0  # the face's top left in the atlas, inside its gutter

    @property
    def outer(self):
        return self.w + 2 * self.g, self.h + 2 * self.g


def pack(regions, widths=(32, 64, 128, 256, 512)):
    """Shelf-packs regions (tallest first) into the power-of-two atlas of least area, at most twice as tall as wide;
    returns (w, h)."""
    order = sorted(range(len(regions)), key=lambda i: (-regions[i].outer[1], -regions[i].outer[0]))
    widest = max((r.outer[0] for r in regions), default=1)
    best = None
    for W in widths:
        if widest > W:
            continue
        x = y = shelf = 0
        places = {}
        for i in order:
            w, h = regions[i].outer
            if x + w > W:
                y, x, shelf = y + shelf, 0, 0
            places[i] = (x, y)
            x, shelf = x + w, max(shelf, h)
        H = 16
        while H < y + shelf:
            H *= 2
        if H > 2 * W and W != widths[-1]:
            continue
        if best is None or W * H < best[0] * best[1]:
            best = (W, H, places)
    if best is None:
        raise ValueError('faces too large for one atlas')
    W, H, places = best
    for i, (px, py) in places.items():
        regions[i].x, regions[i].y = px + regions[i].g, py + regions[i].g
    return W, H


def blit(atlas, region, canvas):
    """Copies a face into the atlas, its edge pixels repeated into the gutter so filtering never bleeds."""
    g = region.g
    for yy in range(-g, canvas.h + g):
        for xx in range(-g, canvas.w + g):
            atlas.putpixel((region.x + xx, region.y + yy), canvas.get(xx, yy) + (255,))


def new_atlas(w, h):
    return Image.new('RGBA', (w, h), (255, 0, 255, 255))
