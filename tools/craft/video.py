"""Screens that play: a card's screen as the launcher's card video (its `video` material), drawn in the card's own
pixels, one a unit, while the card's focused clip plays (docs/THEMING.md in the launcher, "Card videos").

A screen is registered where its picture is painted on a face (register(), from paint.SCREEN, arcade_kit.SCR and
PICTURE), so its glass is wherever that face is, turned or tipped with it. The launcher plays one video a card, so a
card's playing screen is the one with pictures that come and go over it, or else its biggest that moves.

Over the screen's own picture come the pictures a clip shows on it (Overlay, Sprite, Window): parts with no geometry
(Part.virtual) whose clip channels say when each shows and where it is, so the choreography that brought boxes out in
front of the glass now draws them into the video, at the same moments.

A frame starts and ends the clip at its rest picture (the face's own paint), so the card looks the same until it's
focused, and the video loops as the clip does.
"""
import shutil
import subprocess

from PIL import Image

from . import paint
from .motion import FPS

SCALE = 8          # each of the screen's pixels as 8 x 8 in the video: sharp, and H.264's half-size colour stays inside
LIFT = 0.03        # the quad's distance in front of the glass, clear of it (CARDS.md: at least 0.02)


def register(cv, x, y, w, h, painter, corners=None):
    """A screen painted on cv (a face's canvas, painted by Model.paint_atlas) at (x, y), w x h pixels; painter(cv, t,
    length) paints its picture at t seconds into a clip of length seconds (length 0: at rest); corners, a colour its
    corner pixels are painted over everything in."""
    # a canvas that paints a picture spanning several boxes through to one of them (oddities_handhelds._Window): the
    # screen belongs to the box whose face holds its middle (their faces are in one plane, a pixel a unit, so its
    # glass reaches over the others' from there)
    while getattr(cv, 'target', None) is not None:
        x, y, cv = x - cv.dx, y - cv.dy, cv.target
    box = getattr(cv, 'box', None)
    if box is None or w < 2 or h < 2 or not (0 <= x + w / 2 < cv.w and 0 <= y + h / 2 < cv.h):
        return
    screens = box.part.model.screens
    key = (id(box), cv.face, x, y)
    if key not in screens:
        screens[key] = Screen(box, cv.face, x, y, w, h, painter, (cv.w, cv.h), corners)


class Screen:
    def __init__(self, box, face, x, y, w, h, painter, canvas_size, corners=None):
        self.box, self.face, self.part = box, face, box.part
        self.x, self.y, self.w, self.h = x, y, w, h
        self.painter, self.corners = painter, corners
        self.canvas_size = canvas_size
        self.layers = sorted(self.part.screen_layers, key=lambda layer: layer.order)

    @property
    def moves(self):
        return bool(self.layers) or getattr(self.painter, 'moves', False)

    # -- where it is ---------------------------------------------------------------------------------------------
    @property
    def quad(self):
        """The glass's corners in the model's units at rest (top left, top right, bottom right, bottom left, as seen
        from outside), LIFT in front of the face."""
        from .gltf import face_corners
        from .model import _rotate
        tl, tr, br, bl = (_rotate(c, self.box.rot, self.box.origin) for c in face_corners(self.box, self.face))
        cw, ch = self.canvas_size
        n = self.normal

        def at(u, v):
            return tuple(tl[i] + (tr[i] - tl[i]) * u / cw + (bl[i] - tl[i]) * v / ch + n[i] * LIFT for i in range(3))
        x0, y0, x1, y1 = self.x, self.y, self.x + self.w, self.y + self.h
        return at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)

    @property
    def normal(self):
        from .gltf import NORMAL
        from .model import _rotate
        return _rotate(NORMAL[self.face], self.box.rot, (0, 0, 0))

    # -- what it shows -------------------------------------------------------------------------------------------
    def frame(self, clip, t):
        length = clip.length if clip else 0.0
        cv = paint.Canvas(self.w, self.h, '#000000', 'front')
        self.painter(cv, t, length)
        for layer in self.layers:
            if clip is not None:
                layer.draw(cv, clip, t)
        if self.corners:
            for x, y in ((0, 0), (self.w - 1, 0), (0, self.h - 1), (self.w - 1, self.h - 1)):
                cv.put(x, y, cv.col(self.corners))
        img = Image.new('RGB', (self.w, self.h))
        img.putdata([c for row in cv.px for c in row])
        return img

    def first_frame(self):
        return self.frame(None, 0.0)

    def frames(self, clip):
        for k in range(round(clip.length * FPS)):
            yield self.frame(clip, k / FPS).resize((self.w * SCALE, self.h * SCALE), Image.NEAREST)


def playing_screen(model):
    """The card's screen that plays, or None: one with pictures coming and going over it, or else its biggest that
    moves. Paints the card's atlas (which registers its screens)."""
    model.paint_atlas()
    screens = list(model.screens.values())
    orphans = [p.name for p in model.root.parts() if p.screen_layers and not any(s.part is p for s in screens)]
    if orphans:
        raise ValueError(f'{model.id}: pictures come and go on {", ".join(orphans)}, but no screen is painted on it '
                         '(paint it with PICTURE)')
    layered = [s for s in screens if s.layers]
    if len(layered) > 1:
        raise ValueError(f'{model.id}: pictures come and go on {len(layered)} screens; the launcher plays one a card')
    if layered:
        return layered[0]
    moving = [s for s in screens if s.moves]
    return max(moving, key=lambda s: s.w * s.h) if moving else None


# -- pictures over a screen ---------------------------------------------------------------------------------------
class Overlay:
    """A picture over the screen (or over area = (x, y, w, h) of it), shown while its part is brought out
    (c.show(part, spans, part.out))."""

    def __init__(self, part, picture, area, order, colour):
        self.part, self.picture, self.area, self.order, self.colour = part, picture, area, order, colour

    def draw(self, cv, clip, t):
        if clip.value(self.part, 'position', t)[2] <= 0:
            return
        x, y, w, h = self.area
        sub = paint.Canvas(w, h, self.colour, 'front')
        for op in (_ops(self.picture, w, h, t, clip.length) if self.picture else []):
            op(sub)
        _blit(cv, sub, x, y)


class Sprite:
    """A figure drawn over the screen at (x, y) from its top left, shown while show (a part) is brought out, moved
    by its own part's offsets (x right, y up, in pixels)."""

    def __init__(self, show, part, rows, pal, x, y, order):
        self.show, self.part, self.rows, self.pal, self.x, self.y, self.order = show, part, rows, pal, x, y, order

    def draw(self, cv, clip, t):
        if clip.value(self.show, 'position', t)[2] <= 0:
            return
        dx, dy, _ = clip.value(self.part, 'position', t)
        x0, y0 = round(self.x + dx), round(self.y - dy)
        for j, row in enumerate(self.rows):
            for i, ch in enumerate(row):
                if ch in self.pal:
                    cv.put(x0 + i, y0 + j, cv.col(self.pal[ch]))


class Window:
    """A picture over part of the screen (rect = (x, y, w, h) from its top left) brought out by its part and grown
    from pivot = (x, y) by the part's scale, as a window opens from its icon (computers_16bit.zoom)."""

    def __init__(self, part, ops, rect, pivot, order, colour):
        self.part, self.ops, self.rect, self.pivot, self.order, self.colour = part, ops, rect, pivot, order, colour

    def draw(self, cv, clip, t):
        if clip.value(self.part, 'position', t)[2] <= 0:
            return
        x, y, w, h = self.rect
        sub = paint.Canvas(w, h, self.colour, 'front')
        for op in self.ops:
            op(sub)
        sx, sy, _ = clip.value(self.part, 'scale', t)
        if abs(sx - 1) < 1e-3 and abs(sy - 1) < 1e-3:
            _blit(cv, sub, x, y)
            return
        px, py = self.pivot
        nw, nh = max(1, round(w * sx)), max(1, round(h * sy))
        small = paint.Canvas(nw, nh, self.colour, 'front')
        for j in range(nh):
            for i in range(nw):
                small.px[j][i] = sub.px[min(h - 1, int(j * h / nh))][min(w - 1, int(i * w / nw))]
        _blit(cv, small, round(px + (x - px) * sx), round(py + (y - py) * sy))


def _blit(cv, sub, x, y):
    for j in range(sub.h):
        for i in range(sub.w):
            cv.put(x + i, y + j, sub.px[j][i])


def _ops(picture, w, h, t, length):
    if getattr(picture, 'moves', False):
        return picture(0, 0, w, h, t=t, length=length)
    return picture(0, 0, w, h)


# -- moving pictures ------------------------------------------------------------------------------------------------
def moving(fn):
    """Marks a picture function (or a painter) as one that takes t and length and changes over the clip."""
    fn.moves = True
    return fn


def loop_shift(t, length, period, speed=4.0):
    """A whole-pixel offset for something scrolling at about speed pixels a second that has moved a whole number of
    periods by the clip's end, so the loop is seamless: 0 at rest."""
    if not length:
        return 0
    turns = max(1, round(length * speed / period))
    return int(turns * period * t / length) % period


def blink(t, length, period=1.0):
    """Whether something blinking about once a period is on at t: on at rest and at the clip's end."""
    if not length:
        return True
    n = max(1, round(length / period))
    return (t * n / length) % 1 < 0.5


# -- encoding -------------------------------------------------------------------------------------------------------
def ffmpeg():
    exe = shutil.which('ffmpeg')
    if not exe:
        raise SystemExit('ffmpeg not found: put it on PATH (it encodes the cards\' screens)')
    return exe


def encode(frames, size, out):
    """Writes frames (RGB images of size) to out as a card video: H.264 in 4:2:0 (Windows can't decode 4:4:4), no
    B-frames (Windows would show every frame a frame or two late), a key frame a second (so a restart is quick), no
    sound, one thread (the same bytes on every run)."""
    w, h = size
    proc = subprocess.Popen(
        [ffmpeg(), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}',
         '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryslow', '-tune', 'animation', '-crf', '18',
         '-bf', '0', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-g', str(FPS), '-threads', '1',
         '-movflags', '+faststart', '-an', str(out)], stdin=subprocess.PIPE)
    for img in frames:
        proc.stdin.write(img.convert('RGB').tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit(f'ffmpeg could not encode {out}')
