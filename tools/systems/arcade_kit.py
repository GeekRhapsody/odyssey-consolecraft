"""The arcade cards' kit (arcade.py has the cards): the cabinet builder, Cabinet, the screens' made-up games,
the controls and the moves the cabinets' clips share.

Cabinet puts up the shell's bands from the floor (an upright's side panels, or a candy cabinet's cheeks round its
monitor, with the body between them; turned bands for its slopes), the monitor's bezel set back between them and
tipped back, the control panel standing out in front, the marquee lit, a coin door or a coin plate; a driving
cabinet adds its dash, wheel, pedals and seat.
"""
import math

from craft import F, H, P, R, V, VENTS, parts, video
from craft.colour import mix, rgb, shade
from craft.font import measure, pixels as glyph_pixels
from craft.paint import FACE_TINT, RIM, SCENES as KIT_SCENES, SPRITES

FLAT = ('front', 'back', 'left', 'right', 'top', 'bottom')
_TINTS = {}


def tint(colour, k):
    key = (colour, k)
    if key not in _TINTS:
        _TINTS[key] = shade(rgb(colour), k)
    return _TINTS[key]


# -- paint ---------------------------------------------------------------------------------------------------------
def RIMMED(face):
    """The 1-pixel bevel round a face, for a box built with rim=False so that its painted sides join their
    neighbours' without a seam."""
    return lambda cv: cv.rim(RIM[face])


def DIM(k=-1.8):
    """Everything painted so far, darker and greyer: a lit face's unlit look."""
    def paint(cv):
        cv.px = [[mix(shade(c, k), (70, 70, 78), 0.3) for c in row] for row in cv.px]
    return paint


def SCR(scene, **kw):
    """A screen's whole face, painted by scene(cv, w, h, **kw): it plays while the card is focused (craft.video) if
    the scene moves (marked by video.moving: it takes t and length)."""
    moves = getattr(scene, 'moves', False)

    def painter(cv, t, length):
        scene(cv, cv.w, cv.h, **(dict(kw, t=t, length=length) if moves else kw))
    painter.moves = moves

    def paint(cv):
        scene(cv, cv.w, cv.h, **kw)
        video.register(cv, 0, 0, cv.w, cv.h, painter)
    return paint


def CHECKS(colour, size=2):
    """A chequerboard over the face, every other square colour."""
    def paint(cv):
        c = cv.col(colour)
        for j in range(cv.h):
            for i in range(cv.w):
                if (i // size + j // size) % 2:
                    cv.put(i, j, c)
    return paint


def turn_zy(z, y, rot, oy, oz):
    """(z, y) turned by rot degrees about x round (oy, oz), as a box's rot turns it (+ tips its top forward)."""
    a = math.radians(rot)
    dy, dz = y - oy, z - oz
    return oz + math.sin(a) * dy + math.cos(a) * dz, oy + math.cos(a) * dy - math.sin(a) * dz


class Art:
    """Paint as a function of place: shapes in a plane's own coordinates (a cabinet's side: z forward, y up; a control
    panel's top: x across, z forward), the last one a pixel falls in giving its colour. A side's boxes add their
    rectangles (turned, for a slope) to rects, and edge colours the side's outline (an upright's T-moulding, a candy
    cabinet's rounded edge), so the side reads as one panel however many boxes make it. A shape may name the faces it
    is painted on (text is left off the left side, where it would read backwards)."""

    def __init__(self, fill, *shapes, edge=None):
        self.fill, self.shapes, self.edge, self.rects = fill, list(shapes), edge, []

    def _in(self, u, v):
        if v < 0:
            return True
        for z0, y0, z1, y1, rot, oy, oz in self.rects:
            z, y = turn_zy(u, v, -rot, oy, oz) if rot else (u, v)
            if z0 <= z <= z1 and y0 <= y <= y1:
                return True
        return False

    def at(self, u, v, face=None):
        if self.edge and not all(self._in(u + a, v + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            return self.edge
        colour = self.fill
        for shape in self.shapes:
            if (len(shape) < 3 or face in shape[2]) and shape[0](u, v):
                colour = shape[1]
        return colour


def poly(points, colour):
    def hit(u, v):
        inside = False
        for k in range(len(points)):
            (u1, v1), (u2, v2) = points[k], points[k - 1]
            if (v1 > v) != (v2 > v) and u < (u2 - u1) * (v - v1) / (v2 - v1) + u1:
                inside = not inside
        return inside
    return hit, colour


def stroke(points, width, colour):
    """A line width thick through points."""
    def hit(u, v):
        for (u1, v1), (u2, v2) in zip(points, points[1:]):
            du, dv = u2 - u1, v2 - v1
            k = max(0.0, min(1.0, ((u - u1) * du + (v - v1) * dv) / (du * du + dv * dv)))
            if (u - u1 - k * du) ** 2 + (v - v1 - k * dv) ** 2 <= width * width / 4:
                return True
        return False
    return hit, colour


def rect(u0, v0, u1, v1, colour):
    return (lambda u, v: u0 <= u <= u1 and v0 <= v <= v1), colour


def ring(u, v, r, colour):
    return (lambda a, b: (a - u) ** 2 + (b - v) ** 2 <= r * r), colour


def words(text, u, v, colour, du=-1, dv=-1, up=False, lean=0.0):
    """Text in the 3x5 font from (u, v), its top left: its columns step along u by du (-1 on a right side, which reads
    from the front back), its rows along v by dv (-1 down a side, +1 towards the front of a panel). up= runs it up a
    right side instead, reading upwards with its letters' tops to the front, each letter stepped back by lean a pixel
    (so a slope's text keeps its letters square)."""
    if up:
        lit, at = set(), 0
        for ch in text:
            lit |= {(math.floor(u - y - 0.5 - lean * at), math.floor(v + at + x + 0.5)) for x, y in glyph_pixels(ch)}
            at += measure(ch) + 1
    else:
        lit = {(math.floor(u + du * (x + 0.5)), math.floor(v + dv * (y + 0.5))) for x, y in glyph_pixels(text)}
    return (lambda a, b: (math.floor(a), math.floor(b)) in lit), colour, ('right', 'top')


def outlined(text, u, v, colour, edge, **kw):
    """Text with a 1-pixel outline of edge round it (words())."""
    return [words(text, u + a, v + b, edge, **kw) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] + \
        [words(text, u, v, colour, **kw)]


def flame(base, tip, width, colours):
    """A flame licking up from base (z, y) towards tip: tapering layers of colours, the hottest innermost."""
    (zb, yb), (zt, yt) = base, tip
    out = []
    for k, c in enumerate(colours):
        f = 1 - k / len(colours)
        w = width / 2 * f
        out.append(poly([(zb - w, yb), (zb + w, yb), (zb + (zt - zb) * f, yb + (yt - yb) * f)], c))
    return out


def side_paint(art, box, face):
    """A left or right face painted from art at each pixel's (z, y), turned with its box."""
    rot, (_, oy, oz) = box.rot[0], box.origin

    def paint(cv):
        k = FACE_TINT[face]
        for j in range(cv.h):
            y = box.to[1] - j - 0.5
            for i in range(cv.w):
                z = box.to[2] - i - 0.5 if face == 'right' else box.frm[2] + i + 0.5
                cv.put(i, j, tint(art.at(*(turn_zy(z, y, rot, oy, oz) if rot else (z, y)), face), k))
    return paint


def top_paint(art, box):
    """A top face painted from art at each pixel's (x, z)."""
    def paint(cv):
        k = FACE_TINT['top']
        for j in range(cv.h):
            for i in range(cv.w):
                cv.put(i, j, tint(art.at(box.frm[0] + i + 0.5, box.frm[2] + j + 0.5, 'top'), k))
    return paint


# -- screens: made-up games, painted on a monitor's glass ----------------------------------------------------------
def _sky(cv, w, h, top, bottom, rows=None):
    rows = rows or h
    for j in range(rows):
        cv.rect(0, j, w, 1, mix(top, bottom, j / max(1, rows - 1)))


def _bars(cv, w, fill='#F6D23A', back='#C02A20', hurt=0):
    """A fighting game's two health bars across the top, the timer between them; hurt pixels of the second bar's
    health gone."""
    n = w // 2 - 3
    cv.rect(1, 1, n, 1, back)
    cv.rect(1, 1, n - 2, 1, fill)
    cv.rect(w - 1 - n, 1, n, 1, back)
    if n - 2 - hurt > 0:
        cv.rect(w + 1 - n + hurt, 1, n - 2 - hurt, 1, fill)
    cv.rect(w // 2 - 1, 0, 2, 3, '#F4F4F4')


# Each takes t and length (seconds into a clip of length seconds, 0 at rest: the picture the glass shows) and, while
# the card is focused, moves a little, ending where it began (video.loop_shift and video.blink).
@video.moving
def sc_ocean(cv, w, h, t=0.0, length=0.0):
    """Under the sea: water darkening downwards, shafts of light, weed on a sandy floor, a sunken chest; the shafts
    drift and the weed sways."""
    _sky(cv, w, h, '#58C0EC', '#0C3070')
    s = video.loop_shift(t, length, 7, 1.5)
    for k in range(1 - s, w + 7, 7):
        for j in range(h // 2):
            x = k + j // 3
            if 0 <= x < w:
                cv.put(x, j, mix(cv.get(x, j), (230, 250, 255), 0.3))
    cv.rect(0, h - 2, w, 2, '#D6BA78')
    sway = 0 if video.blink(t, length, 0.9) else 1
    for k in range(1, w - 6, 3):
        cv.rect(k, h - 3 - (k + sway) % 3, 1, 1 + (k + sway) % 3, '#2E9A4A')
    cv.rect(w - 5, h - 4, 3, 2, '#8A5424')
    cv.rect(w - 5, h - 4, 3, 1, '#C08A3A')


@video.moving
def sc_west(cv, w, h, t=0.0, length=0.0):
    """A western street at noon: a hot sky, a saloon and a store, a dusty road; a tumbleweed rolls through."""
    _sky(cv, w, h, '#F4A048', '#F8D890', h - 3)
    cv.rect(0, h - 3, w, 3, '#C48A50')
    cv.rect(0, h - 3, w, 1, '#A86E3A')
    cv.rect(0, 3, 6, h - 6, '#8C4A26')
    cv.rect(0, 3, 6, 1, '#B86A36')
    cv.rect(1, 5, 2, 2, '#3A1C0C')
    cv.rect(4, 5, 1, 2, '#3A1C0C')
    cv.rect(1, h - 6, 4, 3, '#5A2C14')
    cv.rect(w - 5, 5, 5, h - 8, '#6A3A1C')
    cv.rect(w - 6, 4, 6, 1, '#E8D8A0')
    cv.rect(w - 4, 7, 2, 2, '#2A160A')
    cv.rect(w // 2 + 1, h - 5, 1, 2, '#3A7A3A')
    cv.rect(w // 2, h - 4, 3, 1, '#3A7A3A')
    if length and 0.2 < t / length < 0.8:
        x = round(w + 1 - (w + 3) * (t / length - 0.2) / 0.6)
        hop = 1 if int(t * 6) % 2 else 0
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            cv.put(x + dx, h - 4 - hop + dy, cv.col('#9A6A30'))


@video.moving
def sc_flight(cv, w, h, t=0.0, length=0.0):
    """Flying low over the sea: a deep sky, clouds, an island on the horizon, the sea; the clouds and the waves go
    by."""
    _sky(cv, w, h, '#2A5ACC', '#9AD0F4', h - 4)
    cv.rect(0, h - 4, w, 4, '#1A4A9A')
    s = video.loop_shift(t, length, 6, 4.0)
    for k in range(-s, w, 3):
        for i in range(2):
            if 0 <= k + i < w:
                cv.put(k + i, h - 3 + (k + s) % 2, cv.col('#3A78C8'))
    cv.rect(w - 7, h - 5, 5, 1, '#3A8A3A')
    cv.rect(w - 6, h - 6, 3, 1, '#4AA04A')
    c = video.loop_shift(t, length, w, 2.0)
    for x, y, n in ((2, 2, 5), (w - 9, 4, 6), (5, 6, 3)):
        for i in range(n):
            cv.put((x + i - c) % w, y, cv.col('#F4F8FF'))
        for i in range(n - 2):
            cv.put((x + 1 + i - c) % w, y - 1, cv.col('#FFFFFF'))


@video.moving
def sc_fight(cv, w, h, t=0.0, length=0.0):
    """A fighting game's stage: a temple under a blue sky, a wooden floor, the health bars; the second fighter's bar
    runs down as the round goes on, and is full again by the next."""
    _sky(cv, w, h, '#6EC0F4', '#E4F2FA', h - 3)
    cv.rect(0, h - 6, w, 3, '#9AB4CC')
    c = w // 2
    cv.rect(c - 3, h - 9, 6, 1, '#9A2A22')
    cv.rect(c - 4, h - 8, 8, 1, '#9A2A22')
    cv.rect(c - 2, h - 7, 4, 4, '#D8C8A0')
    cv.rect(c - 1, h - 5, 2, 2, '#4A2A1A')
    cv.rect(0, h - 3, w, 3, '#B07040')
    for k in range(1, w, 4):
        cv.rect(k, h - 2, 2, 1, '#8A5230')
    _bars(cv, w, hurt=_hurt(t, length, w))


def _hurt(t, length, w):
    """How many pixels of the second fighter's health bar the round has taken by t: two at each of three hits, then
    the bar full again for the next round; none at rest."""
    if not length:
        return 0
    u = t / length
    hits = sum(1 for at in (0.3, 0.5, 0.7) if u >= at)
    return 0 if u >= 0.9 else min(w // 2 - 5, 2 * hits)


@video.moving
def sc_brawl(cv, w, h, t=0.0, length=0.0):
    """A street brawler at night: a moon over the rooftops, lit windows, a neon sign, the pavement; windows go on
    and off and the sign flickers."""
    _sky(cv, w, h, '#0C0C2C', '#3A2A5C', h - 3)
    cv.disc(w - 3.5, 2.5, 1.5, '#F4EEC8')
    flip = not video.blink(t, length, 1.2)
    for x0, top, wd in ((0, 4, 5), (5, 6, 4), (9, 3, 4), (13, 5, 5)):
        cv.rect(x0, top, wd, h - 3 - top, '#1C1A30')
        for y in range(top + 1, h - 4, 2):
            for x in range(x0 + 1, min(w, x0 + wd - 1), 2):
                lit = (x * 3 + y) % 4 != 0
                if lit != (flip and (x + y) % 5 == 0):
                    cv.rect(x, y, 1, 1, '#F2C040')
    if video.blink(t, length, 0.5):
        cv.rect(6, 7, 3, 1, '#FF4AA8')
    cv.rect(0, h - 3, w, 3, '#4A4A56')
    cv.rect(0, h - 3, w, 1, '#8A8A96')


@video.moving
def sc_ninja(cv, w, h, t=0.0, length=0.0):
    """A ninja game at sunset: a great red sun, a pagoda's silhouette, tiled rooftops to leap between; the rooftops
    go by."""
    _sky(cv, w, h, '#5A2A7A', '#F8A050')
    cv.disc(4.5, 5.5, 3.2, '#FFE070')
    for k, (dx, wd) in enumerate(((1, 3), (0, 5), (1, 3), (0, 5))):
        cv.rect(w - 6 + dx, 2 + 2 * k, wd, 1, '#0E0A1C')
        cv.rect(w - 5, 3 + 2 * k, 3, 1, '#0E0A1C')
    s = video.loop_shift(t, length, w, 4.0)
    for x0, top, wd in ((0, h - 4, 7), (9, h - 5, w - 9)):
        for i in range(wd):
            x = (x0 + i - s) % w
            cv.rect(x, top, 1, h - top, '#2A1A2A')
            cv.put(x, top, cv.col('#6A4A5A'))
            if (i - 1) % 3 == 0 and i >= 1:
                cv.put(x, top + 2, cv.col('#3E2A3E'))


@video.moving
def sc_dusk(cv, w, h, t=0.0, length=0.0):
    """A fighting game on a rooftop at dusk: towers against a violet sky, the health bars; the towers' lamps blink
    and the second fighter's bar runs down."""
    _sky(cv, w, h, '#3A1A6A', '#F08A8A', h - 3)
    on = video.blink(t, length, 0.7)
    for k, (x0, top, wd) in enumerate(((0, 6, 3), (3, 4, 2), (6, 8, 3), (12, 5, 3), (16, 7, 4))):
        cv.rect(x0, top, wd, h - 3 - top, '#2A1A4A')
        if on or k % 2:
            cv.rect(x0 + 1, top + 1, 1, 1, '#F8D070')
    cv.rect(0, h - 3, w, 3, '#5A4A72')
    cv.rect(0, h - 3, w, 1, '#8A7AA2')
    _bars(cv, w, '#5AE0F0', '#8A1A6A', hurt=_hurt(t, length, w))


@video.moving
def sc_arena(cv, w, h, t=0.0, length=0.0):
    """An HD fighter's arena: lightning across a deep blue sky over a neon floor, the health bars; the lightning
    flickers and the floor's lights run."""
    _sky(cv, w, h, '#0A1440', '#3A6AD8', h - 3)
    flash = video.blink(t, length, 0.35)
    for n, x in enumerate((3, w - 6)):
        if flash or n == 0:
            for y in range(3, h - 4):
                cv.rect(x + (1 if (y // 2) % 2 else 0), y, 1, 1, '#F8F070')
    cv.rect(0, h - 3, w, 3, '#141838')
    s = video.loop_shift(t, length, 3, 2.0)
    for k in range(-s, w, 3):
        if k >= 0:
            cv.rect(k, h - 3, 1, 3, '#2A9AD0')
    cv.rect(0, h - 3, w, 1, '#5AE0F8')
    _bars(cv, w, '#F8F070', '#2A2A8A', hurt=_hurt(t, length, w))


@video.moving
def sc_race(cv, w, h, t=0.0, length=0.0):
    """A racing game: the road running to the horizon between green verges, hills, a blue sky; the kerbs and the
    centre line rush towards the player."""
    hz = h // 2 - 1
    _sky(cv, w, h, '#3A7AE0', '#BEE2FA', hz)
    for x in range(w):
        hill = int(2 + 1.5 * math.sin(x * 0.7))
        cv.rect(x, hz - hill, 1, hill, '#5A8A6A')
    cv.rect(0, hz, w, h - hz, '#3AA040')
    c = w / 2
    s = video.loop_shift(t, length, 2, 8.0)
    for j in range(hz, h):
        half = max(1, round(w * 0.46 * (j - hz + 1) / (h - hz)))
        x0 = round(c - half)
        cv.rect(x0, j, 2 * half, 1, '#5A5A64')
        kerb = '#E8E8E8' if (j + s) % 2 else '#D02A2A'
        cv.rect(max(0, x0 - 1), j, 1, 1, kerb)
        cv.rect(x0 + 2 * half, j, 1, 1, kerb)
        if (j + s) % 2 == 0:
            cv.rect(round(c) - 1, j, 1, 1, '#F4F4F4')


@video.moving
def sc_ski(cv, w, h, t=0.0, length=0.0):
    """A snowboarding game: a white slope falling away under a blue sky, a snowy peak, pines and gates; the slope's
    tracks run up past the rider."""
    _sky(cv, w, h, '#2A6AD8', '#A8D8F8', 7)
    for x in range(w):
        p = max(0, round(6 - abs(x - w * 0.7) * 0.8))
        cv.rect(x, 7 - p, 1, p, '#7A8AB0')
        cv.rect(x, 7 - p, 1, min(p, 2), '#F4F8FF')
    cv.rect(0, 7, w, h - 7, '#F2F6FC')
    # the tracks repeat every 5 columns, and every 10 rows moves them 5 columns: scrolling by 10 rows loops
    s = video.loop_shift(t, length, 10, 4.0)
    for k in range(-h - 5, w + 5, 5):
        for j in range(7, h):
            x = k + (j - 7 + s) // 2
            if 0 <= x < w:
                cv.put(x, j, cv.col('#D8E4F2'))
    for x, y in ((2, 8), (w - 3, 9), (4, h - 4), (w - 6, h - 3)):
        cv.rect(x, y, 1, 1, '#2A7A4A')
        cv.rect(x - 1, y + 1, 3, 1, '#2A7A4A')
        cv.rect(x, y + 2, 1, 1, '#6A4A2A')
    cv.rect(w // 2 - 2, 9, 1, 2, '#E83A3A')
    cv.rect(w // 2 + 2, 11, 1, 2, '#3A6AE8')


@video.moving
def sc_bubbles(cv, w, h, t=0.0, length=0.0):
    """A bubble puzzle: rows of coloured bubbles hanging in a well, the launcher's arrow at the bottom; the arrow
    swings from side to side as it aims."""
    cv.rect(0, 0, w, h, '#16244E')
    cv.rect(0, 0, 2, h, '#C8A040')
    cv.rect(w - 2, 0, 2, h, '#C8A040')
    cols = ('#E84A4A', '#F6D23A', '#3AB04A', '#3A78E8', '#C85AE8')
    for row in range(4):
        for k in range((w - 4) // 2 - row % 2):
            cv.disc(3 + row % 2 + 2 * k, 2 + 2 * row, 1.0, cols[(k + row * 2) % 5])
    cv.rect(w // 2 - 2, h - 2, 4, 2, '#8A8AA0')
    aim = (0, -1, 0, 1)[int(4 * t * max(1, round(length / 1.6)) / length) % 4] if length else 0
    cv.rect(w // 2 - 1 + aim, h - 3, 2, 1, '#F4F4F4')


@video.moving
def sc_court(cv, w, h, t=0.0, length=0.0):
    """A basketball game: the crowd in the stands, the backboard and hoop, a polished wooden court; the crowd
    cheers (its colours jump about)."""
    cv.rect(0, 0, w, 5, '#2A2438')
    jump = 0 if video.blink(t, length, 0.5) else 1
    for y in range(1, 5):
        for x in range(y % 2, w, 2):
            cv.rect(x, y, 1, 1, ('#E8A070', '#5A8AE8', '#E8E070', '#E85A5A')[(x + y + jump) % 4])
    for j in range(5, h):
        cv.rect(0, j, w, 1, mix('#E8A858', '#B8682A', (j - 5) / max(1, h - 6)))
    cv.rect(0, 9, w, 1, '#F8F0E0')
    cv.rect(w // 3, 9, 1, h - 9, '#F8F0E0')
    cv.rect(w - 4, 2, 3, 4, '#F4F4F4')
    cv.rect(w - 3, 3, 1, 2, '#E83A30')
    cv.rect(w - 7, 6, 4, 1, '#F0702A')
    cv.rect(w - 6, 7, 2, 1, '#F4F4F4')


@video.moving
def sc_kart(cv, w, h, t=0.0, length=0.0):
    """A kart racer: a track curving away between red and white kerbs, bright grass, balloons in a sunny sky; the
    kerbs rush by and the balloons bob."""
    hz = 5
    _sky(cv, w, h, '#4AA8F8', '#C8E8FC', hz)
    cv.rect(0, hz, w, h - hz, '#5AC84A')
    s = video.loop_shift(t, length, 2, 8.0)
    for j in range(hz, h):
        k = (j - hz + 1) / (h - hz)
        half = max(1, round(w * 0.4 * k))
        cx = round(w * 0.55 + (1 - k) * 4)
        cv.rect(cx - half, j, 2 * half, 1, '#8A8A94')
        kerb = '#E83A3A' if (j + s) % 2 else '#F4F4F4'
        cv.rect(cx - half - 1, j, 1, 1, kerb)
        cv.rect(cx + half, j, 1, 1, kerb)
    up = video.blink(t, length, 1.0)
    for n, (x, c) in enumerate(((2, '#E84AA8'), (6, '#F6D23A'), (w - 3, '#3A9AE8'))):
        dy = 0 if up or n % 2 else 1
        cv.disc(x + 0.5, 2 + dy, 1.1, c)
        cv.rect(x, 3 + dy, 1, 1, '#F4F4F4')


@video.moving
def sc_castle(cv, w, h, t=0.0, length=0.0):
    """A laserdisc adventure's painted scene: a dark castle against a fiery sky, its drawbridge down over the moat;
    the towers' windows flicker like torchlight and the moat glints."""
    _sky(cv, w, h, '#5A1A3A', '#F8A040', h - 2)
    flicker = video.blink(t, length, 0.4)
    for n, (x0, top) in enumerate(((2, 2), (w - 5, 3))):
        cv.rect(x0, top, 3, h - 2 - top, '#1E1426')
        cv.rect(x0, top - 1, 1, 1, '#1E1426')
        cv.rect(x0 + 2, top - 1, 1, 1, '#1E1426')
        cv.rect(x0 + 1, top + 2, 1, 1, '#F8D060' if flicker or n else '#F89030')
    cv.rect(2, 5, w - 4, h - 7, '#2A1C32')
    cv.rect(w // 2 - 1, h - 6, 2, 4, '#0A0610')
    cv.rect(w // 2 - 2, h - 2, 4, 1, '#7A5232')
    cv.rect(0, h - 2, w // 2 - 2, 2, '#2A4A8A')
    cv.rect(w // 2 + 2, h - 2, w - w // 2 - 2, 2, '#2A4A8A')
    glint = video.loop_shift(t, length, w // 2 - 2, 2.0) if w // 2 > 4 else 0
    cv.rect(1 + glint % max(1, w // 2 - 4), h - 1, 2, 1, '#5A8AD8')


MAZE = ['##############',
        '#.....##.....#',
        '#.##.#..#.##.#',
        '#.##......##.#',
        '#....####....#',
        '##.#.#..#.#.##',
        '#..#......#..#',
        '#.###.##.###.#',
        '#............#',
        '#.####..####.#',
        '##############']


@video.moving
def sc_maze(cv, w, h, t=0.0, length=0.0):
    """A maze game: blue walls on black, a dot in every other step of its corridors; the four in the corners are
    power dots, which blink."""
    on = video.blink(t, length, 0.5)
    corners = {(1, 1), (len(MAZE[0]) - 2, 1), (1, len(MAZE) - 3), (len(MAZE[0]) - 2, len(MAZE) - 3)}
    for j, row in enumerate(MAZE[:h]):
        for i, ch in enumerate(row[:w]):
            dot = ch != '#' and (i + j) % 2 == 0 and (on or (i, j) not in corners)
            cv.rect(i, j, 1, 1, '#2A3AE8' if ch == '#' else ('#F8C8A0' if dot else '#000008'))


@video.moving
def sc_climb(cv, w, h, t=0.0, length=0.0):
    """A climbing game: red girders across a black screen, ladders between them, a prize at the top, which
    flashes."""
    cv.rect(0, 0, w, h, '#000004')
    for k, y in enumerate(range(h - 1, 0, -4)):
        x0 = 0 if k % 2 else 2
        cv.rect(x0, y, w - 2, 1, '#E03A4A')
        for x in range(x0, x0 + w - 2, 2):
            cv.rect(x, y, 1, 1, '#F87A8A')
        if y > 3:
            lx = w - 4 if k % 2 == 0 else 2
            cv.rect(lx, y - 3, 1, 3, '#3AD8E8')
            cv.rect(lx + 2, y - 3, 1, 3, '#3AD8E8')
    cv.rect(w // 2 - 1, 0, 2, 1, '#F8E040' if video.blink(t, length, 0.6) else '#F8F8F8')


@video.moving
def sc_desert(cv, w, h, t=0.0, length=0.0):
    """A desert adventure: a blazing sky and sun, a rock arch, sand dunes rolling away; the dunes' crests shimmer
    in the heat."""
    _sky(cv, w, h, '#F89030', '#F8E0A0', h - 3)
    cv.disc(w - 4.5, 3.5, 2.0, '#FFF4C0')
    cv.rect(2, 3, 2, h - 6, '#A0522A')
    cv.rect(7, 4, 2, h - 7, '#A0522A')
    cv.rect(2, 3, 7, 2, '#A0522A')
    cv.rect(2, 3, 7, 1, '#C8743A')
    s = video.loop_shift(t, length, 4, 2.0)
    for x in range(w):
        top = h - 4 + round(math.sin(x * 0.5))
        cv.rect(x, top, 1, h - top, '#E8B868')
        if (x + s) % 4 != 3 or not s:
            cv.rect(x, top, 1, 1, '#F8D898')


@video.moving
def sc_menu(cv, w, h, t=0.0, length=0.0):
    """A console arcade's game menu: its title, then the games' names as lines of light; the highlight steps down
    the list and back to the top."""
    cv.rect(0, 0, w, h, '#0E1648')
    cv.rect(0, 0, w, 1, '#E83A3A')
    rows = list(range(2, h, 2))
    pick = int(len(rows) * t / length) % len(rows) if length else 0
    for k, j in enumerate(rows):
        cv.rect(2, j, w - 4 - (k * 3) % 4, 1, '#F8F0A0' if (k == pick and length and t > 0) else '#A8B8F0')


@video.moving
def sc_shmup(cv, w, h, t=0.0, length=0.0):
    """A vertical shooter: deep space, stars, a ringed planet, a formation of enemy fighters coming down; the stars
    stream past and the formation sways."""
    _sky(cv, w, h, '#05061C', '#1A1050')
    s = video.loop_shift(t, length, h, 6.0)
    for i in range(w * h // 10):
        cv.rect((i * 37 + 11) % w, ((i * 53 + 7) + s) % h, 1, 1, '#F4F4FF' if i % 3 else '#6A6AA0')
    cv.disc(w - 4, 6, 2.2, '#C86AE0')
    cv.rect(w - 8, 6, 8, 1, '#F0C0F8')
    sway = (0, 1, 0, -1)[int(4 * t * max(1, round(length / 1.2)) / length) % 4] if length else 0
    for k in range(3):
        x = 2 + 4 * k + sway
        cv.rect(x, 2, 3, 1, '#E8403A')
        cv.rect(x + 1, 3, 1, 1, '#F8A040')


@video.moving
def sc_platform(cv, w, h, t=0.0, length=0.0):
    """A platformer: the kit's side-scrolling sky, hills and bricks, going by."""
    KIT_SCENES['sky'](cv, 0, 0, w, h, t=t, length=length)


# Figures for screens (original shapes, and the kit's), moved over the pictures by the clips.
FIGURES = dict(SPRITES, **{
    'sub': ['..#..', '.###.', '#####', '##.##'],
    'cowboy': ['.###.', '#####', '..#..', '.###.', '..#..', '.#.#.'],
    'plane': ['..#..', '#####', '..#..', '.###.'],
    'fighter': ['.##..', '.##..', '####.', '.##.#', '.##..', '.#.#.', '#...#'],
    'brawler': ['.##..', '.##.#', '#####', '.##..', '.##..', '.#.#.', '##.##'],
    'ninja': ['.###.', '.#.##', '#####', '.###.', '.#.#.', '#...#'],
    'car': ['.###.', '#####', '#.#.#'],
    'kart': ['..#..', '.###.', '#####', '#...#'],
    'boarder': ['.#.', '###', '.#.', '#.#', '###'],
    'bubble': ['.#.', '###', '.#.'],
    'knight': ['.##..', '.##.#', '####.', '.##.#', '.#.#.'],
    'runner': ['###', '#.#', '###'],
    'skimmer': ['...#.', '.###.', '#####', '.#.#.'],
    'spark': ['##', '##'],
    'bar': ['########'],
})


def mirror(rows):
    return [r[::-1] for r in rows]


# -- the cabinet ---------------------------------------------------------------------------------------------------
class Cabinet:
    """A cabinet standing on the floor, its front towards +z. Built up in bands (each a slice of its height: its sides
    from a front z back to a back z), then its monitor, control panel, marquee and coin; the parts a clip moves are
    returned by the methods that make them."""

    def __init__(self, m, width, cheek, colour, art, front=None, setback=1, yaw=0):
        self.m, self.w, self.t, self.colour, self.art = m, width, cheek, colour, art
        self.front = front or colour          # the cheeks' front: an upright's T-moulding
        self.setback = setback
        holder = m.part('stand', (0, 0, 0), rot=(0, yaw, 0)) if yaw else m
        self.root = holder.part('cab', (0, 0, 0))

    def band(self, y0, y1, zf, zb, full=False, front=(), body=None, colour=None, top=True, rot=0, origin=None,
             proud=0.02, rim=True):
        """A slice of the cabinet from y0 to y1, its sides from zf back to zb: one box across the whole width (full), or
        the two cheeks (an upright's side panels) with the body between them, its front at body (default set back by
        setback; False for none). front= paints the front (rim=False leaves off its bevel). rot turns the slice about x
        round origin (y, z) for a slope (+ tips it forward); a turned slice stands proud at the sides, so its sides
        never fight its neighbours' (give overlapping turned slices different prouds). Returns the box with that
        front."""
        w, t, colour = self.w / 2, self.t, colour or self.colour
        oy, oz = origin or (y0, zf)
        self.art.rects.append((zb, y0, zf, y1, rot, oy, oz))
        tops = [RIMMED('top')] if top else []
        faces = list(front) + ([RIMMED('front')] if rim else [])
        turn = dict(rot=(rot, 0, 0), origin=(0, oy, oz)) if rot else {}
        e = proud if rot else 0
        if full:
            b = self.root.box((-w - e, y0, zb), (w + e, y1, zf), colour, rim=False, top=tops, flat=('back', 'bottom'),
                              front=faces, **turn)
            b.faces['left'], b.faces['right'] = [side_paint(self.art, b, 'left')], [side_paint(self.art, b, 'right')]
            return b
        wide = t >= 2
        for sx in (-1, 1):
            x0, x1 = (w - t - e, w + e) if sx > 0 else (-w - e, -w + t + e)
            outer = 'right' if sx > 0 else 'left'
            b = self.root.box((x0, y0, zb), (x1, y1, zf), self.front, rim=False, front=[RIMMED('front')] if wide else [],
                              top=tops if wide else [], flat=('left' if sx > 0 else 'right', 'back', 'bottom') +
                              (() if wide else ('front', 'top')), **turn)
            b.faces[outer] = [side_paint(self.art, b, outer)]
        if body is False:
            return None
        bz = zf - self.setback if body is None else body
        return self.root.box((-w + t, y0, zb), (w - t, y1, bz), colour, rim=False, top=tops, front=faces,
                             flat=('back', 'bottom', 'left', 'right'), **turn)

    def slope(self, foot, top, margin=1.5, depth=6, full=False, ext=(0, 0), colour=None, back=False, proud=0.02):
        """The cheeks (or a full slice) along a monitor's slope from foot (y, z) to top: their front parallel to the
        bezel's, margin in front of it, depth deep; ext reaches them further down and up. No body: the bezel fills it.
        back= for a monitor facing the back."""
        (yf, zf), (yt, zt) = foot, top
        tilt = math.atan2(abs(zf - zt), yt - yf)
        length = math.hypot(yt - yf, zf - zt)
        y0, y1 = yf - ext[0], yf + length + ext[1]
        if back:
            zc = zf - margin / math.cos(tilt)
            return self.band(y0, y1, zc + depth, zc, full=full, body=False, colour=colour, rot=math.degrees(tilt),
                             origin=(yf, zc), proud=proud)
        zc = zf + margin / math.cos(tilt)
        return self.band(y0, y1, zc, zc - depth, full=full, body=False, colour=colour, rot=-math.degrees(tilt),
                         origin=(yf, zc), proud=proud)

    def screen(self, foot, top, glass, mid, scene, surround, depth=3, recess=1, width=None, above=(), below=(),
               sides=(), name='bezel', turn=0, **scene_args):
        """The monitor: its bezel a slab between the cheeks from foot (y, z) up the slope to top, tipped back, the glass
        (w, h) set back in it by recess, its middle mid up the slope, showing scene; above, below and sides paint the
        bezel round it; turn=180 faces it the other way. Returns its part, whose .glass is (x0, y0, x1, y1, z) in the
        part's own frame, for figures on the picture."""
        (yf, zf), (yt, zt) = foot, top
        tilt = math.degrees(math.atan2(abs(zf - zt), yt - yf))
        length = math.ceil(math.hypot(yt - yf, zf - zt))
        part = self.root.part(name, (0, yf, zf), rot=(-tilt, turn, 0))
        bw = (width or self.w - 2 * self.t) / 2
        gw, gh = glass
        x0, x1 = -gw / 2, gw / 2
        g0 = yf + round(mid - gh / 2)
        g1, y1, zb = g0 + gh, yf + length, zf - depth
        flat = ('back', 'bottom', 'left', 'right', 'top')
        part.box((-bw, yf, zb), (x0, y1, zf), surround, rim=False, flat=flat, front=list(sides), name=f'{name}_l')
        part.box((x1, yf, zb), (bw, y1, zf), surround, rim=False, flat=flat, front=list(sides), name=f'{name}_r')
        part.box((x0, yf, zb), (x1, g0, zf), surround, rim=False, flat=flat, front=list(below), name=f'{name}_b')
        part.box((x0, g1, zb), (x1, y1, zf), surround, rim=False, flat=flat, front=list(above), name=f'{name}_t')
        part.box((x0, g0, zb), (x1, g1, zf - recess), '#101014', rim=False, flat=('back', 'bottom', 'left', 'right', 'top'),
                 front=[SCR(scene, **scene_args)], name=f'{name}_glass')
        part.glass = (x0, g0, x1, g1, zf - recess)
        return part

    def panel(self, y, z, depth, width, colour, art=None, h=3, tilt=5, ends=1, front=(), turn=0, name='panel'):
        """The control panel standing out in front: its top's front edge at height y and z, reaching back depth, tipped
        up at the back by tilt; ends steps its front corners in (cut or rounded corners); turn=180 faces it the other
        way. Returns its part; its top is at y in its own frame."""
        part = self.root.part(name, (0, y - h, z), rot=(tilt, turn, 0))
        w, zb = width / 2, z - depth
        pieces = [((-w, y - h, zb), (w, y, z - ends), [])]
        if ends:
            pieces.append(((-w + ends, y - h, z - ends), (w - ends, y, z), list(front)))
        else:
            pieces[0] = ((-w, y - h, zb), (w, y, z), list(front))
        for frm, to, ops in pieces:
            b = part.box(frm, to, colour, rim=False, flat=('back', 'bottom'), front=ops + [RIMMED('front')],
                         left=[RIMMED('left')], right=[RIMMED('right')])
            b.faces['top'] = ([top_paint(art, b)] if art else []) + [RIMMED('top')]
        return part

    def dimmer(self, parent, name, x0, x1, y0, y1, z, ops, colour='#202024'):
        """A lit face's unlit look (ops, then darkened): a box sunk just behind the face (x0..x1, y0..y1 at z), which
        the clip brings out in front of it by .out."""
        part = parent.part(name, ((x0 + x1) / 2, y0, z))
        # 0.02 in from the face's edges, so its sides never lie in the planes of the cabinet's own (they'd flicker)
        part.box((x0 + 0.02, y0 + 0.02, z - 0.4), (x1 - 0.02, y1 - 0.02, z - 0.02), colour, rim=False,
                 front=list(ops) + [DIM()],
                 flat=('back', 'left', 'right', 'top', 'bottom'), name=f'{name}_face')
        part.out = (0, 0, 0.46)
        return part

    def sign(self, name, frm, to, colour, face, rot=0, origin=None, rim=True):
        """A lit sign standing on the cabinet (a marquee's lightbox, a POP sign): a box whose front, face, is lit at
        rest, with its unlit look sunk behind it (.off, for flickers); rot tips it about x round origin (y, z). Returns
        its part, its pivot at the middle of its foot."""
        oy, oz = origin or (frm[1], (frm[2] + to[2]) / 2)
        part = self.root.part(name, ((frm[0] + to[0]) / 2, oy, oz), rot=(rot, 0, 0))
        part.box(frm, to, colour, rim=rim, front=list(face), name=f'{name}_box')
        part.off = self.dimmer(part, f'{name}_off', frm[0], to[0], frm[1], to[1], to[2], face)
        return part

    def pod(self, name, frm, to, colour, front=()):
        """A box standing on the cabinet (a speaker), a part of its own for the clip to pump."""
        part = self.root.part(name, ((frm[0] + to[0]) / 2, frm[1], (frm[2] + to[2]) / 2))
        part.box(frm, to, colour, front=list(front), name=f'{name}_box')
        return part

    def door(self, x0, x1, y0, y1, z, colour='#2C2D31', entries=2, lit='#C81E1E'):
        """A coin door 0.5 proud of the front at z: its coin entries lit red, each with its slot, and its lock.
        Returns the right-hand entry's slot (x, y, z), for the coin."""
        w, h = round(x1 - x0), round(y1 - y0)
        ops = [F(0, 0, w, h, 'base+0.8'), R(w // 2 - 1, h - 5, 2, 2, '#4A4C52'), P(w // 2 - 1, h - 5, '#C8CAD0')]
        slot = None
        for k in range(entries):
            ex = round(w * (k + 1) / (entries + 1)) - 1
            ops += [R(ex, 2, 2, 4, lit), V(ex + 1, 3, 2, '#200404'), H(ex, 7, 2, '#E8E8E0')]
            slot = (x0 + ex + 1.5, y1 - 4, z + 0.5)
        self.root.box((x0, y0, z), (x1, y1, z + 0.5), colour, name='coin_door', front=ops)
        return slot

    def wheel(self, hub, tilt, r, colour='#1E1E24'):
        """A steering wheel facing the player (+z), tipped back by tilt on its column: returns the wheel's part, which
        turns about the column (a + turn about z steers left)."""
        x, y, z = hub
        column = self.root.part('column', hub, rot=(-tilt, 0, 0))
        column.box((x - 0.5, y - 0.5, z - 6), (x + 0.5, y + 0.5, z - 0.5), '#2A2A30', rim=False, flat=FLAT, name='shaft')
        wheel = column.part('wheel', hub)
        a = 1.0
        for k, (frm, to) in enumerate((((x - r + a, y + r - a, z - 0.5), (x + r - a, y + r, z + 0.5)),
                                       ((x - r + a, y - r, z - 0.5), (x + r - a, y - r + a, z + 0.5)),
                                       ((x - r, y - r + a, z - 0.5), (x - r + a, y + r - a, z + 0.5)),
                                       ((x + r - a, y - r + a, z - 0.5), (x + r, y + r - a, z + 0.5)),
                                       ((x - r + a, y - 0.4, z - 0.3), (x + r - a, y + 0.4, z + 0.3)),
                                       ((x - 0.4, y - r + a, z - 0.3), (x + 0.4, y - 0.4, z + 0.3)))):
            wheel.box(frm, to, colour, rim=False, flat=FLAT, name=f'wheel{k}')
        wheel.box((x - 1.2, y - 1.2, z - 0.4), (x + 1.2, y + 1.2, z + 0.6), '#3A3A42', rim=False, name='hub',
                  front=[P(0, 0, '#E8E8E0'), P(1, 1, '#E83A30')], flat=('back', 'bottom', 'left', 'right', 'top'))
        return wheel

    def seat(self, z0, z1, y0, y1, y2, width, colour, base='#1C1C22', tilt=12, bolsters=False, back=()):
        """A driving seat on its pedestal, its player facing -z: the pedestal from y0, the cushion's top at y1 from z0
        to z1, its back rising behind it (at z1) to y2, tipped back by tilt; back= paints the back's rear. Returns its
        part, pivoting at its foot, for bounces."""
        part = self.root.part('seat', (0, y0, (z0 + z1) / 2))
        w = width / 2
        part.box((-w + 2, y0, z0 + 1.5), (w - 2, y1 - 1.5, z1 - 1.5), base, name='pedestal',
                 front=[VENTS(1, 1, round(width) - 6, 2, 'base-1', period=2, vertical=True)])
        part.box((-w, y1 - 1.5, z0), (w, y1, z1 - 1), colour, name='cushion')
        turn = dict(rot=(tilt, 0, 0), origin=(0, y1 - 1.5, z1))
        part.box((-w, y1 - 1.5, z1 - 3.5), (w, y2, z1), colour, name='backrest', front=list(back), **turn)
        if bolsters:
            for sx in (-1, 1):
                part.box((sx * w - 1.2, y1 - 1, z1 - 3.4), (sx * w + 1.2, y2 - 5, z1 - 0.4), shade(rgb(colour), -0.6),
                         name=f'bolster{sx}', **turn)
        return part


def stick(parent, name, x, y, z, ball, h=3.0, shaft='#2A2A30'):
    """A ball-top stick standing at (x, y, z): a part a clip can tip about its foot."""
    part = parent.part(name, (x, y, z))
    part.box((x - 0.35, y, z - 0.35), (x + 0.35, y + h, z + 0.35), shaft, rim=False, flat=FLAT, name=f'{name}_shaft')
    part.box((x - 1, y + h - 0.5, z - 1), (x + 1, y + h + 1.5, z + 1), ball, rim=False, name=f'{name}_ball',
             top=[P(0, 0, 'base+1.5')], front=[P(0, 0, 'base+1.2'), P(1, 1, 'base-0.8')],
             flat=('back', 'bottom', 'left', 'right'))
    return part


def buttons(parent, name, spots, y, colour, s=1.4, h=0.5):
    """Round buttons standing on a panel at y, at spots [(x, z)]: boxes of parent (for the ones a clip doesn't
    press)."""
    for k, (x, z) in enumerate(spots):
        parent.box((x - s / 2, y, z - s / 2), (x + s / 2, y + h, z + s / 2), colour, rim=False, name=f'{name}{k}',
                   top=[P(0, 0, 'base+1.3')], flat=('back', 'bottom', 'left', 'right', 'front'))


def button(parent, name, x, y, z, colour, s=1.4, h=0.5, lit=None):
    """A round button standing at (x, y, z), a part a clip can press; lit= gives it a lamp (.lamp) that lights its
    top."""
    part = parent.part(name, (x, y, z))
    buttons(part, f'{name}_cap', [(x, z)], y, colour, s, h)
    if lit:
        a = s / 2 - 0.1
        part.lamp = parts.light(part, f'{name}_lit', (x - a, y, z - a), (x + a, y + h, z + a), lit, face='top',
                                inset=0.3)
    return part


def layout(x, z, n, gap=1.8):
    """A player's n buttons to the right of their stick at (x, z): two rows of three (6), an arc of four, or a row."""
    if n == 6:
        return [(x + 3 + gap * i, z + dz) for dz in (0.9, -0.9) for i in range(3)]
    if n == 4:
        return [(x + 3 + gap * i, z + (0.6, -0.2, -0.6, -0.6)[i]) for i in range(4)]
    return [(x + 3 + gap * i, z) for i in range(n)]


def rings(sticks, n, colour):
    """A panel overlay's rings round each player's stick and buttons (layout())."""
    out = []
    for x, z in sticks:
        out.append(ring(x, z, 1.7, colour))
        out += [ring(bx, bz, 0.95, colour) for bx, bz in layout(x, z, n)]
    return out


def controls(panel, y, sticks, n, colours, balls, hits=3):
    """Each player's stick and n buttons standing on a panel's top at y (layout()), the buttons in colours by place
    (one tuple for every player, or a tuple of them, one a player); player 1's first hits buttons are parts a clip can
    press. Returns (the sticks, the pressable buttons)."""
    out, pressable = [], []
    for p, (x, z) in enumerate(sticks):
        out.append(stick(panel, f'stick{p + 1}', x, y, z, balls[p]))
        cols = colours[p] if isinstance(colours[0], tuple) else colours
        for i, (bx, bz) in enumerate(layout(x, z, n)):
            col = cols[i % len(cols)]
            if p == 0 and i < hits:
                pressable.append(button(panel, f'btn{i}', bx, y, bz, col))
            else:
                buttons(panel, f'b{p}_{i}', [(bx, bz)], y, col)
    return out, pressable


def starts(panel, y, spots, colour='#F4F4F0'):
    """The start buttons on a panel's top at y, at spots: the first (1P) with a lamp that lights it. Returns it."""
    first = button(panel, 'start', spots[0][0], y, spots[0][1], colour, s=1.2, lit='#FFE04A')
    buttons(panel, 'start2', spots[1:], y, colour, s=1.2)
    return first


def doors(w, colour='base-0.8', lock='#5A5A62', kick='base-1.4'):
    """A candy cabinet's lower front, w across: its two doors with their locks, and the kick plate."""
    d = (w - 6) // 2
    return [R(0, -2, w, 2, kick), F(2, 3, d, 19, colour), F(w - 2 - d, 3, d, 19, colour), P(d, 5, lock),
            P(w - d, 5, lock)]


def coin(parent, name, slot, hide):
    """A coin facing the front, hidden at rest at slot + hide inside the cabinet: coin_in() puts it in the slot."""
    x, y, z = (a + b for a, b in zip(slot, hide))
    part = parent.part(name, (x, y, z))
    r, a = 1.3, 0.45
    for k, (frm, to) in enumerate((((x - a, y - r, z - 0.25), (x + a, y + r, z + 0.25)),
                                   ((x - r, y - a, z - 0.25), (x - a, y + a, z + 0.25)),
                                   ((x + a, y - a, z - 0.25), (x + r, y + a, z + 0.25)))):
        part.box(frm, to, '#F6CE50' if k == 0 else '#DCAA34', rim=False, flat=FLAT, name=f'{name}_{k}')
    part.hide = hide
    return part


def figure(bezel, name, rows, colour, x, y):
    """A figure of pixels standing in front of a monitor's glass, its top left x across and y up from the glass's
    bottom left."""
    x0, y0, _, _, z = bezel.glass
    return parts.pixels(bezel, name, FIGURES[rows] if isinstance(rows, str) else rows, {'#': colour}, x0 + x, y0 + y,
                        z + 0.05)


def hidden(bezel, name, rows, colour, x, y):
    """A figure waiting behind the glass at rest (a shot, a fireball): .out brings it in front of the glass, and its
    child .fig moves over the picture."""
    x0, y0, _, _, z = bezel.glass
    hold = bezel.part(f'{name}_hold', (x0 + x, y0 + y, z))
    hold.fig = parts.pixels(hold, name, FIGURES[rows], {'#': colour}, x0 + x, y0 + y, z - 0.45)
    hold.out = (0, 0, 0.5)
    return hold


def lamp(parent, name, frm, to, ops, face='top'):
    """A painted lamp, off at rest: a box sunk just under the face it lights (frm..to on it, its outer face painted
    ops), which the clip brings out by .out."""
    part = parts.light(parent, name, frm, to, '#FFFFFF', face=face, inset=0.3)
    box = next(part.boxes())
    box.flat.discard(face)
    box.faces[face] = list(ops)
    return part


# -- clips ---------------------------------------------------------------------------------------------------------
def coin_in(c, coin, t, start=(0, 7, 5), dur=1.0, flips=2):
    """The coin pops into sight at start (from its slot), flips over and over as it arcs and drops into the slot,
    shrinking into it; it moves to its start and back to its rest inside the cabinet scaled to nothing."""
    a = tuple(s - h for s, h in zip(start, coin.hide))      # its rest to the start
    b = tuple(-h for h in coin.hide)                         # its rest to the slot
    t0, t1 = t - 0.1, t + dur + 0.1

    def pos(u):
        s = t0 + u * (t1 - t0)
        if s <= t:
            return tuple(v * (s - t0) / 0.1 for v in a)
        if s >= t + dur:
            return tuple(v * (t1 - s) / 0.1 for v in b)
        k = (s - t) / dur
        p = [p + (q - p) * k * k for p, q in zip(a, b)]
        p[1] += 3.0 * math.sin(math.pi * k) * (1 - k)
        return tuple(p)

    def size(u):
        s = (t0 - 0.05) + u * (t1 - t0 + 0.1)
        if s < t0:
            k = -(s - t0 + 0.05) / 0.05
        elif s < t:
            k = -1.0
        elif s < t + 0.25:
            v = (s - t) / 0.25
            k = -1 + v + 0.3 * math.sin(math.pi * v)
        elif s < t + dur - 0.12:
            k = 0.0
        elif s < t + dur:
            k = -(s - t - dur + 0.12) / 0.12
        elif s < t1:
            k = -1.0
        else:
            k = -1 + (s - t1) / 0.05
        return (k, k, k)
    c.curve(coin, 'position', t0, t1 - t0, pos)
    c.curve(coin, 'scale', t0 - 0.05, t1 - t0 + 0.1, size)
    c.tween(coin, 'rotation', t + 0.1, dur - 0.2, (360 * flips, 0, 0))


def blink(c, lamp, t, n=3, on=0.18, off=0.14):
    """A lamp flashing n times from t; returns when the last flash ends."""
    spans = [(t + k * (on + off), t + k * (on + off) + on) for k in range(n)]
    c.show(lamp, spans, lamp.out)
    return spans[-1][1]


def press_start(c, start, t, n=2, depth=0.35):
    """START flashing n times from t and pressed as the last flash ends; returns then."""
    end = blink(c, start.lamp, t, n=n)
    c.press(start, end - 0.05, depth=depth)
    return end


def waggle(c, stick, t, dur, amp=22, cycles=2.0):
    """A stick rolled round and round (and back to the middle)."""
    c.curve(stick, 'rotation', t, dur, lambda u: (amp * math.sin(2 * math.pi * cycles * u) * math.sin(math.pi * u), 0,
                                                    amp * math.cos(2 * math.pi * cycles * u) * math.sin(math.pi * u)))


def push(c, stick, t, dur, angles):
    """A stick pushed over to angles (x: + towards the player, z: - to the right) and held, then let go."""
    c.curve(stick, 'rotation', t, dur, lambda u: tuple(a * min(1, 5 * math.sin(math.pi * u)) for a in angles))


def steer(c, stick, t, dur, points, amp=18):
    """A stick flicked the way a figure's path() through points goes, segment by segment."""
    pts = [(0, 0, 0)] + list(points) + [(0, 0, 0)]
    n = len(pts) - 1

    def fn(u):
        f = min(n - 1e-9, u * n)
        i = int(f)
        dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        d = math.hypot(dx, dy) or 1
        k = math.sin(math.pi * (f - i)) ** 0.5
        return (-amp * dy / d * k, 0, -amp * dx / d * k)
    c.curve(stick, 'rotation', t, dur, fn)


def pump(c, part, times, k=0.14, dur=0.3):
    """A speaker swelling to each beat."""
    for t in times:
        c.curve(part, 'scale', t, dur, lambda u: (k * math.sin(math.pi * u),) * 3)
