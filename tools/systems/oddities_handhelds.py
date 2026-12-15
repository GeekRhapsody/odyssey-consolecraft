"""The rarer handhelds, standing up: the Mega Duck, Gamate, Game Master, GP32, Game.com, Arduboy, N-Gage, Watara
Supervision, the WonderSwans and the Steam Deck; and devices for systems with no hardware of one maker: a PDA for
Palm OS, a dedicated LCD handheld, and phones for Android, J2ME and Symbian."""
import math

from craft import (UPRIGHT, BTN, C, DIAG, DOTS, F, GRAD, H, LABEL, LED, P, PICTURE, R, S, SCREEN, STRIPES, T, V, VENTS,
                   Model, parts)
from craft.colour import shade
from craft import SPRITES, font, video
from craft.paint import MOVING, SCENES, Canvas
from systems import card

ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')


# -- painting a face made of several boxes ----------------------------------------------------------------------------
class _Window(Canvas):
    """A whole face's canvas that paints only the part of it one box shows."""

    def __init__(self, target, w, h, dx, dy):  # noqa: D107 - no pixels of its own: it paints through to target
        self.w, self.h, self.face, self.base = w, h, target.face, target.base
        self.target, self.dx, self.dy = target, dx, dy

    def put(self, x, y, c):
        # the 'space' scene puts some of its stars as colour strings, which the atlas can't copy
        self.target.put(x - self.dx, y - self.dy, self.col(c) if isinstance(c, str) else c)

    def get(self, x, y):
        return self.target.get(x - self.dx, y - self.dy)


def _window(ops, w, h, dx, dy):
    def paint(cv):
        win = _Window(cv, w, h, dx, dy)
        for op in ops:
            op(win)
    return paint


def _insets(r):
    """How far each row of a corner of radius r is set in, from the edge inwards, to round it in whole pixels."""
    out = []
    for k in range(math.ceil(r)):
        a = round(r - math.sqrt(max(0.0, r * r - (r - k - 0.5) ** 2)))
        if a <= 0:
            break
        out.append(a)
    return out


def _rows(left, right):
    """A corner's rows, (left inset, right inset) from the edge inwards, from the two corners' insets."""
    n = max(len(left), len(right))
    return [(left[k] if k < len(left) else 0, right[k] if k < len(right) else 0) for k in range(n)]


def _outline(w, h, top, bottom):
    """The rim's shading round a rounded face's outline (the boxes' own rims would draw lines where they meet)."""
    def inset(r):
        if r < len(top):
            a, b = top[r]
        elif r >= h - len(bottom):
            a, b = bottom[h - 1 - r]
        else:
            a, b = 0, 0
        return round(a), round(b)

    def paint(cv):
        for r in range(h):
            a, b = inset(r)
            cv.put(a, r, shade(cv.get(a, r), 0.5))
            cv.put(w - 1 - b, r, shade(cv.get(w - 1 - b, r), -0.6))
        for x in range(w):
            rows = [r for r in range(h) if inset(r)[0] <= x <= w - 1 - inset(r)[1]]
            if rows:
                cv.put(x, rows[0], shade(cv.get(x, rows[0]), 1.0))
                cv.put(x, rows[-1], shade(cv.get(x, rows[-1]), -1.0))
    return paint


def _rounded(part, name, x0, x1, y0, y1, z0, z1, colour, top=(), bottom=(), face=(), top_face=(), **faces):
    """An upright slab facing +z with rounded corners, built in rows: the main box, and above and below it a box a
    row, set in at its ends by top[k] and bottom[k] ((left, right), k from the edge). face= paints the whole front as
    one picture (x from the slab's left edge, y down from its top) across the boxes; top_face= paints the top row's
    top; faces= paint the main box's other faces. Returns the main box."""
    w, h = round(x1 - x0), round(y1 - y0)
    ops = list(face) + [_outline(w, h, list(top), list(bottom))]
    nt, nb = len(top), len(bottom)
    main = part.box((x0, y0 + nb, z0), (x1, y1 - nt, z1), colour, name=name, rim=False,
                    front=[_window(ops, w, h, 0, nt)], **faces)
    for k, (a, b) in enumerate(bottom):
        part.box((x0 + a, y0 + k, z0), (x1 - b, y0 + k + 1, z1), colour, name=f'{name}_b{k}', rim=False,
                 front=[_window(ops, w, h, a, h - k - 1)])
    for k, (a, b) in enumerate(top):
        part.box((x0 + a, y1 - k - 1, z0), (x1 - b, y1 - k, z1), colour, name=f'{name}_t{k}', rim=False,
                 front=[_window(ops, w, h, a, k)], top=list(top_face) if k == 0 else [])
    return main


def RR(x, y, w, h, c, r=1):
    """A rectangle with its corners rounded off by r pixels."""
    def paint(cv):
        for k in range(r):
            cut = r - k
            cv.rect(x + cut, y + k, w - 2 * cut, 1, c)
            cv.rect(x + cut, y + h - 1 - k, w - 2 * cut, 1, c)
        cv.rect(x, y + r, w, h - 2 * r, c)
    return paint


def TURNED(x, y, w, h, scene, **kw):
    """A screen's picture drawn turned a quarter clockwise, so it reads upright once the handheld is turned a quarter
    anticlockwise (onto its end, or a phone onto its side); it plays (craft.video), turned the same way, if its scene
    moves."""
    def turned(cv, X, Y, t=0.0, length=0.0):
        up = Canvas(h, w, cv.base, cv.face)
        SCENES[scene](up, 0, 0, h, w, **dict(kw, t=t, length=length))
        for j in range(w):
            for i in range(h):
                cv.put(X + w - 1 - j, Y + i, up.col(up.px[j][i]))

    def painter(cv, t, length):
        turned(cv, 0, 0, t, length)
    painter.moves = scene in MOVING

    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        turned(cv, X, Y)
        video.register(cv, X, Y, w, h, painter)
    return paint


def _turned_rows(rows):
    """A sprite turned a quarter clockwise."""
    h, w = len(rows), max(len(r) for r in rows)
    return [''.join(rows[h - 1 - c][r] if r < len(rows[h - 1 - c]) else '.' for c in range(h)) for r in range(w)]


def _buzz(c, part, t, dur, amp=0.45):
    """A phone's vibration: a quick rattle that dies away."""
    c.shake(part, t, dur, amp=(amp, 0, amp * 0.4), cycles=dur * 22)


def _bump(v):
    """A curve out to v and back, smoothly (for a position, a rotation or a scale)."""
    return lambda u: tuple(k * math.sin(math.pi * u) ** 2 for k in v)


def _stir(amp, turns=2):
    """A stick stirred round in circles, growing from rest and dying back to it (a curve for a rotation)."""
    return lambda u: (amp * math.sin(math.pi * u) * math.sin(2 * math.pi * turns * u), 0,
                      amp * math.sin(math.pi * u) * math.cos(2 * math.pi * turns * u))


def _disc(part, name, cx, cy, z0, z1, r, colour, face=(), **kw):
    """A round button or disc standing on a face (facing +z), the blocky way: a plus of three boxes."""
    a = round(r * 0.55, 2)
    part.box((cx - r, cy - a, z0), (cx + r, cy + a, z1), colour, name=f'{name}_h', front=list(face), **kw)
    part.box((cx - a, cy + a, z0), (cx + a, cy + r, z1), colour, name=f'{name}_u', **kw)
    part.box((cx - a, cy - r, z0), (cx + a, cy - a, z1), colour, name=f'{name}_d', **kw)


def _tap_lamps(part, name, spots, z, colour='#FFFFFF', size=1):
    """Little flashes on a screen where it's touched: lamps sunk under the face (parts.light), one a spot."""
    return [parts.light(part, f'{name}{k}', (x - size / 2, y - size / 2, z - 1), (x + size / 2, y + size / 2, z), colour)
            for k, (x, y) in enumerate(spots)]


def _onto_end(c, part, t, dur, half_w, half_h, up=True):
    """Turns an upright part (pivot at its middle) a quarter anticlockwise onto its left end (up) or back down onto
    its bottom edge, arcing high enough that no corner dips through the table on the way."""
    k = 1 if up else -1
    reach = math.hypot(half_w, half_h) - half_h
    c.tween(part, 'rotation', t, dur, (0, 0, 90 * k), ease='out')
    c.tween(part, 'position', t, dur, (0, (half_w - half_h) * k, 0), ease='out')
    c.curve(part, 'position', t, dur, lambda u: (0, (reach + 1) * math.sin(math.pi * (1 - (1 - u) ** 3)), 0))


# -- Bandai's WonderSwans --------------------------------------------------------------------------------------------
WS_GREYS = ('#2A2E26', '#5A6252', '#8A9480', '#A3AA92')


def _wonderswan(mid, colour):
    """The WonderSwan (colour=False, Skeleton Green) or the WonderSwan Color (Crystal Blue): the same body a little
    wider, the buttons the WonderSwans' own (two diamonds of four at the left, A and B at the right), the cartridge in
    the back. Both clips turn the handheld on its end for a game played upright, each its own way."""
    if colour:
        title, hw, case, btn, bezel, glass, dark = ('WonderSwan Color', 28, '#2F6FD6', '#F1ECDF', '#EDEEF0',
                                                    '#24252E', '#1E2130')
        tl, y_c, x_c, ab_c = 5.69, (-21.7, 26), (-21.7, 10.6), (21.7, 11.2)
        note = ('the WonderSwan Color in Crystal Blue, its colour screen and its two diamonds of buttons; its focused '
                'clip powers it on, spins it up in a hop, turns it on its end for a shooter played upright, and pops '
                'its cartridge out of the back and in again')
    else:
        title, hw, case, btn, bezel, glass, dark = ('WonderSwan', 26.5, '#45B3A2', '#E4E2DA', '#C3C7CE', '#7F8676',
                                                    '#24282A')
        tl, y_c, x_c, ab_c = 5.25, (-19.7, 23.8), (-19.7, 7), (19.9, 8.4)
        note = ('the WonderSwan in Skeleton Green, its two diamonds of buttons for playing it either way up; its '
                'focused clip pops the cartridge out of the back in a spin, then turns the handheld on its end for a '
                'game played upright, A pressed as the figure leaps, and lays it back down')
    m = Model(mid, title, UPRIGHT, note=note)
    hop = m.part('hop', (0, 0, 0))
    swan = hop.part('swan', (0, 16, 0))
    top = _rows(_insets(tl), _insets(6.1))
    bl, br = _insets(7), _insets(6.1)
    bottom = [(bl[0], hw - 2.6)] + [(bl[k] if k < len(bl) else 0, br[k - 1] if k - 1 < len(br) else 0)
                                    for k in range(1, max(len(bl), len(br) + 1))]
    if colour:
        face = [RR(13, 0, 34, 26, bezel), R(13, 26, 19, 2, bezel), R(16, 5, 28, 18, glass),
                SCREEN(17, 5, 26, 17, 'sky'), H(18, 24, 18, '#9AA0B0'),
                STRIPES(41, 23, 4, ['#E04040', '#F0C030', '#40B060'], 1),
                R(17, 27, 3, 1, dark), R(22, 27, 3, 1, dark), DOTS(48, 3, 5, 5, 'base-1.2', period=2)]
        screen_box, scene = (-11, 15, 10, 27), 'space'
    else:
        face = [RR(14, 3, 30, 26, bezel), R(15, 2, 14, 1, bezel), R(14, 28, 16, 2, bezel), R(16, 7, 26, 17, glass),
                SCREEN(17, 8, 24, 15, 'lcd', pal=WS_GREYS), H(18, 26, 20, '#8A9098'),
                R(19, 29, 3, 1, dark), R(24, 29, 3, 1, dark), DOTS(45, 4, 5, 5, 'base-1.2', period=2)]
        screen_box, scene = (-9.5, 14.5, 9, 24), 'lcd'
    _rounded(swan, 'shell', -hw, hw, 0, 32, -5, 5, case, top=top, bottom=bottom, face=face,
             right=[H(0, 4, 10, 'base-1')], back=[R(round(hw) - 15, 1, 26, 17, 'base-0.8')])
    # the buttons: the Y and X diamonds, and A and B (the right and lower petals of a third)
    petals = [(y_c[0], y_c[1] + 2.9), (y_c[0] + 2.9, y_c[1]), (y_c[0], y_c[1] - 2.9), (y_c[0] - 2.9, y_c[1]),
              (x_c[0], x_c[1] + 2.9), (x_c[0] + 2.9, x_c[1]), (x_c[0], x_c[1] - 2.9), (x_c[0] - 2.9, x_c[1])]
    for k, (px, py) in enumerate(petals):
        swan.box((px - 1.4, py - 1.4, 5), (px + 1.4, py + 1.4, 5.5), btn, rim=False, name=f'petal{k}',
                 front=[BTN(0, 0, 'base', 3)])
    btn_a = parts.button(swan, 'btn_a', (ab_c[0] + 1.5, ab_c[1] - 1.4, 5), (ab_c[0] + 4.3, ab_c[1] + 1.4, 5.5), btn,
                         front=[BTN(0, 0, 'base', 3)])
    btn_b = parts.button(swan, 'btn_b', (ab_c[0] - 1.4, ab_c[1] - 4.3, 5), (ab_c[0] + 1.4, ab_c[1] - 1.5, 5.5), btn,
                         front=[BTN(0, 0, 'base', 3)])
    cart = swan.part('cart', (-3.1, 23.8, -3.9))
    cart.box((-15.1, 15.4, -5.2), (8.9, 32.2, -2.6), '#2C2E33', name='cart_shell',
             back=[LABEL(2, 2, 20, 12, bg='#F0E8D8', art=('#3060C0', '#F0D040', '#40A050'))],
             top=[VENTS(1, 'c', 22, 1, 'base-1.2', period=2, vertical=True)])
    # the game played upright, waiting under the screen: drawn turned, with its figure
    x0, x1, y0, y1 = screen_box
    vgame = swan.part('vgame', ((x0 + x1) / 2, (y0 + y1) / 2, 4.35))
    vgame.box((x0, y0, 4.2), (x1, y1, 4.5), '#202020', rim=False, name='vgame_glass', flat=('back', 'left', 'right',
                                                                                         'top', 'bottom'),
              front=[TURNED(0, 0, round(x1 - x0), round(y1 - y0), scene, **({} if colour else {'pal': WS_GREYS}))])
    if colour:
        figure = parts.pixels(vgame, 'ship', _turned_rows(['..#..', '.###.', '##.##', '#####', '#.#.#']),
                              {'#': '#F0F0F0'}, x0 + 1, (y0 + y1) / 2 + 2.5, 4.5, depth=0.25)
    else:
        figure = parts.pixels(vgame, 'figure', _turned_rows(['.###.', '#####', '#.#.#', '#####', '.#.#.']),
                              {'#': WS_GREYS[0]}, x0 + 6, (y0 + y1) / 2 + 2.5, 4.5, depth=0.25)

    c = m.clip('focused', 5.0 if colour else 4.8)
    if colour:
        power = parts.button(swan, 'power', (0.1, 3.9, 5), (3.7, 5.7, 5.4), '#E8502E')
        lamp = parts.light(swan, 'lamp', (5, 4.4, 0), (6, 5.4, 5), '#FFB028')
        c.press(power, 0.0, depth=0.3, axis=(0, 0, -1))
        c.show(lamp, [(0.12, 4.95)], lamp.out)
        c.hop(hop, 0.25, dur=0.9, height=7, squash=0.2, spin=(0, 360, 0))
        t = 1.3
    else:
        c.pop(cart, 0.05, 0.9, (0, 15, -1), spin=(0, 360, 0))
        c.squash(hop, 0.95, 0.1, 0.35)
        t = 1.15
    _onto_end(c, swan, t, 0.55, hw, 16, up=True)
    c.squash(hop, t + 0.55, 0.12, 0.4)
    c.show(vgame, [(t + 0.6, t + 2.25)], (0, 0, 0.52))
    if colour:
        c.path(figure, t + 0.7, 1.45, [(5, 1.5, 0), (10, -1.5, 0), (14, 0, 0), (7, 1, 0)])
        c.presses(btn_a, [t + 0.8 + 0.25 * k for k in range(5)], depth=0.4, axis=(0, 0, -1), dur=0.14)
    else:
        for k in range(3):
            c.press(btn_a, t + 0.75 + 0.45 * k, depth=0.4, axis=(0, 0, -1))
            c.path(figure, t + 0.78 + 0.45 * k, 0.4, [(4, 0, 0)])
    c.presses(btn_b, (t + 1.0, t + 1.9), depth=0.4, axis=(0, 0, -1))
    _onto_end(c, swan, t + 2.3, 0.55, hw, 16, up=False)
    c.squash(hop, t + 2.85, 0.12, 0.4)
    if colour:
        c.pop(cart, 4.3, 0.6, (0, 8, -0.5))
    else:
        c.wiggle(hop, 4.3, 0.45, amp=(0, 0, 3), cycles=2)
    return m


@card('wonderswan')
def wonderswan(mid):
    return _wonderswan(mid, colour=False)


@card('wonderswancolor')
def wonderswan_color(mid):
    return _wonderswan(mid, colour=True)


# -- Welback's Mega Duck ---------------------------------------------------------------------------------------------
DUCK = ('#22304E', '#3E5068', '#64786E', '#8AA27C')


@card('megaduck')
def mega_duck(mid):
    m = Model(mid, 'Mega Duck', UPRIGHT, note='the white Mega Duck standing up, its slate bezel with SUPER STEREO SOUND '
              'over the screen, the turquoise D-pad, B and A, and Mega Duck lettered under the pad; its focused clip '
              'pops the cartridge out of the back in a spin, switches on, waddles side to side like a duck while A '
              'and B are played and the figure hops, and ends with a hop')
    shell, slate, turquoise, grey = '#E2E1E2', '#424752', '#5FBABC', '#8A9096'
    body = m.part('body', (0, 0, 0))
    upper = [H(3, 1, 23, 'base-0.6'), H(3, 2, 23, 'base+0.6'), RR(4, 4, 21, 22, slate, r=2),
             T('c', 5, 'STEREO', turquoise, tiny=True), SCREEN(7, 8, 16, 14, 'lcd', pal=DUCK),
             H(6, 23, 17, turquoise), LED(24, 15, '#5A1818'), P(5, 13, turquoise), P(5, 15, turquoise)]
    _rounded(body, 'upper', -14.5, 14.5, 22, 48, -4.5, 4.5, shell, top=_rows([2, 1], [2, 1]), face=upper,
             right=[H(0, 2, 9, 'base-1')])
    lower = [C(7.25, 7.4, 4.8, 'base-0.4'), T(1, 12, 'MEGA', slate), T(3, 17, 'DUCK', slate),
             T(19, 10, 'B', slate, tiny=True), T(25, 10, 'A', slate, tiny=True)]
    lower += [DIAG(19 + 2 * k, 20, 4, 'base-1.2') for k in range(5)]
    _rounded(body, 'lower', -15, 15, 0, 22, -4.5, 4.5, shell, bottom=_rows(_insets(3.7), _insets(6.8)), face=lower,
             right=[H(0, 2, 9, 'base-1')])
    for sx in (-1, 1):
        body.box((sx * 14.5, 23, -2.2), (sx * 15.6, 30, 2.2), '#5E646A', name=f'wheel{sx}',
                 right=[VENTS(0, 0, 4, 7, 'base+1', period=2, vertical=True)])
    dpad = parts.cross(body, 'dpad', -7.75, 14.6, 4.5, size=8, arm=3, h=0.6, colour=turquoise, flat=False)
    btn_b = parts.button(body, 'btn_b', (3.2, 12.6, 4.5), (6.8, 16.2, 5.1), turquoise, front=[BTN(0, 0, 'base', 4)])
    btn_a = parts.button(body, 'btn_a', (8.7, 12.6, 4.5), (12.3, 16.2, 5.1), turquoise, front=[BTN(0, 0, 'base', 4)])
    body.box((1.4, 8.3, 4.5), (5.6, 9.3, 4.9), grey, rim=False, name='select', rot=(0, 0, 8))
    start = body.part('start', (9.4, 8.8, 4.5))
    start.box((7.2, 8.3, 4.5), (11.4, 9.3, 4.9), grey, rim=False, name='start_key', rot=(0, 0, 8))
    knob = body.part('knob', (-10.8, 48, 0))
    knob.box((-12, 48, -1), (-9.6, 48.8, 1), '#5E646A', rim=False, name='knob_cap')
    lamp = parts.light(body, 'lamp', (9.5, 32, 0), (10.5, 33, 4.5), '#FF3A2C')
    cart = body.part('cart', (0, 41, -3.6))
    cart.box((-8.35, 31.6, -4.7), (8.35, 51.1, -2.5), '#26282C', name='cart_shell',
             back=[LABEL(2, 3, 13, 12, bg='#E8E0D0', art=('#3070C0', '#F0C030', '#30A060'))],
             top=[VENTS(1, 'c', 15, 1, 'base-1.2', period=2, vertical=True)])
    hero = parts.pixels(body, 'hero', 'hero', {'#': DUCK[0]}, -5, 34, 4.5)

    def sway(u):
        return 9 * math.sin(2 * math.pi * 3 * u) * math.sin(math.pi * u) ** 0.6

    c = m.clip('focused', 4.6)
    c.squash(body, 0.0, 0.06, 0.25)
    c.pop(cart, 0.12, 1.0, (0, 16, 0), spin=(0, 360, 0))
    c.squash(body, 1.12, 0.1, 0.4)
    c.tween(knob, 'position', 1.25, 0.12, (2, 0, 0))
    c.tween(knob, 'position', 4.4, 0.12, (-2, 0, 0))
    c.show(lamp, [(1.3, 4.45)], lamp.out)
    # the waddle: rocking from one bottom corner to the other, lifted so the corner it rocks on stays on the table
    c.curve(body, 'rotation', 1.5, 2.0, lambda u: (0, 0, sway(u)))
    c.curve(body, 'position', 1.5, 2.0, lambda u: (0, 15 * abs(math.sin(math.radians(sway(u)))), 0))
    for k in range(6):
        t = 1.62 + k * 0.333
        c.press(btn_a if k % 2 else btn_b, t, depth=0.5, axis=(0, 0, -1))
        c.hop(hero, t + 0.02, dur=0.3, height=3, squash=0.0)
    c.curve(dpad, 'rotation', 1.6, 1.8, lambda u: (0, 14 * math.sin(2 * math.pi * 3 * u) * math.sin(math.pi * u), 0))
    c.press(start, 3.6, depth=0.3, axis=(0, 0, -1))
    c.hop(body, 3.75, dur=0.6, height=3, squash=0.15)
    return m


# -- Bit Corporation's Gamate ----------------------------------------------------------------------------------------
GAMATE = ('#1E2814', '#46562A', '#7E9050', '#B8C886')


@card('gamate')
def gamate(mid):
    m = Model(mid, 'Gamate', UPRIGHT, note='the dark grey Gamate standing up, its screen in the black bezel with the red '
              'line rising above its top edge, the big yellow D-pad, the red pills and the yellow A and B; its '
              'focused clip shoots the card up out of its slot in a flip and back, switches on, flies a ship across '
              'the screen while the D-pad rocks and A and B fire, and hops')
    grey, yellow, red, bezel = '#444552', '#EED901', '#BD2C18', '#0A0709'
    body = m.part('body', (0, 0, 0))
    band = [DIAG(38 + k, 27, 16, 'base-0.5') for k in range(3)]
    face = [DOTS(6, 3, 7, 8, '#26272E', period=2), C(9, 17, 5.3, 'base-0.7'), C(9, 17, 4.8, 'base-1')] + band + [
        DIAG(44, 8, 3, red), DIAG(45, 8, 3, red), DIAG(48, 8, 3, red), DIAG(49, 8, 3, red)]
    _rounded(body, 'shell', -28, 28, 0, 29, -4.75, 4.75, grey, top=_rows([3, 2, 1], [3, 2, 1]),
             bottom=_rows([5, 3, 2, 1, 1], [5, 3, 2, 1, 1]), face=face, right=[H(0, 3, 9, 'base-1')])
    section = [RR(1, 1, 23, 25, bezel), H(7, 2, 11, '#8A8A8A'), F(3, 4, 19, 16, red),
               SCREEN(4, 5, 17, 14, 'lcd', pal=GAMATE), T('c', 21, 'GAMATE', '#F0E8B0')]
    _rounded(body, 'section', -12.7, 12.7, 3.2, 31.02, -4.7, 5.65, grey, top=_rows([2, 1], [2, 1]), face=section,
             top_face=[R(2, 2, 18, 1, '#141414')], right=[H(0, 2, 10, 'base-1')])
    body.box((-8.3, 31, 1), (-5.3, 31.7, 3), '#2A2A30', rim=False, name='contrast',
             front=[VENTS(0, 0, 3, 1, 'base+1', period=2, vertical=True)])
    switch = body.part('switch', (20.5, 29, 0.2))
    switch.box((19, 29, -1), (22, 29.8, 1.4), '#2A2A30', rim=False, name='switch_knob')
    dpad = body.part('dpad', (-19, 12, 4.75))
    _disc(dpad, 'dpad', -19, 12, 4.75, 5.5, 4.4, yellow, face=[H(1, 2, 7, 'base-0.8'), V(4, 0, 5, 'base-0.8')])
    btn_a = parts.button(body, 'btn_a', (19.5, 11.4, 4.75), (22.7, 14.6, 5.45), yellow, front=[BTN(0, 0, 'base', 3)])
    btn_b = parts.button(body, 'btn_b', (15.5, 7.9, 4.75), (18.7, 11.1, 5.45), yellow, front=[BTN(0, 0, 'base', 3)])
    card_ = body.part('card', (0, 16.05, -2.05))
    card_.box((-9.2, 1.2, -2.65), (9.2, 30.9, -1.45), '#3A4446', name='card_shell',
              back=[LABEL(2, 3, 14, 16, bg='#F0E0C0', art=('#C04030', '#F0D040', '#305080'))],
              top=[H(1, 0, 16, 'base+1')])
    ship = parts.pixels(body, 'ship', 'ship', {'#': GAMATE[0]}, -7, 23, 5.65)

    c = m.clip('focused', 4.4)
    c.pop(card_, 0.1, 1.3, (0, 36, 0))
    c.turn(card_, 0.1, 1.1, (360, 0, 0))   # upright again before it drops back past the contrast wheel
    c.squash(body, 1.4, 0.1, 0.4)
    c.tween(switch, 'position', 1.55, 0.12, (1.6, 0, 0))
    c.tween(switch, 'position', 4.2, 0.12, (-1.6, 0, 0))
    c.path(ship, 1.7, 2.0, [(4, 2, 0), (9, -1, 0), (13, 1, 0), (6, 3, 0)])
    c.curve(dpad, 'rotation', 1.7, 1.8, lambda u: (12 * math.sin(4 * math.pi * u) * math.sin(math.pi * u),
                                                   12 * math.sin(2 * math.pi * u), 0))
    c.presses(btn_a, (2.0, 2.5, 3.0), depth=0.5, axis=(0, 0, -1))
    c.presses(btn_b, (2.25, 2.75, 3.25), depth=0.5, axis=(0, 0, -1))
    c.hop(body, 3.6, dur=0.6, height=3, squash=0.15)
    return m


# -- Hartung's Game Master -------------------------------------------------------------------------------------------
def gm_road(x, y, w, h, t=0.0, length=0.0):
    """The Game Master's made-up racing game: the road between its edges, its centre line rushing down while it
    plays."""
    s = video.loop_shift(t, length, 4, 8.0)
    return ([R(x, y, w, h, '#B4BEB4'), V(x + 2, y, h, '#6E7672'), V(x + 11, y, h, '#6E7672')] +
            [P(x + 6, y + j, '#8A928E') for j in range(h) if (j - 1 - s) % 4 in (0, 1)])


gm_road.moves = True


@card('gmaster')
def game_master(mid):
    m = Model(mid, 'Game Master', UPRIGHT, note='the slate grey Game Master standing up, its glossy black visor sweeping '
              'down round the silver surround and GAME MASTER in orange under the screen; its focused clip pokes the '
              'cartridge up and back, hammers A and B while the handheld leans left and right to steer the car on its '
              'screen, then pirouettes')
    grey, band, silver, orange, light = '#737F82', '#222021', '#CDCFD3', '#BA5430', '#C2CBCC'
    body = m.part('body', (0, 0, 0))
    # the black band painted on the face: the visor along the top, and the long diagonal down its left side
    wedge = [R(8 + (r - 4) * 4 // 23, r, 44 - (8 + (r - 4) * 4 // 23), 1, band) for r in range(4, 28)]
    face = [R(1, 0, 51, 4, band), R(44, 4, 8, 1, band)] + wedge + [
        DOTS(3, 8, 7, 7, '#3A4042', period=2), BTN(46, 13, light, 2), BTN(50, 11, light, 2),
        DIAG(38, 31, 17, 'base-0.8')]
    _rounded(body, 'shell', -28, 28, 0, 32, -4.3, 4.3, grey, top=_rows([2, 1], [2, 1]),
             bottom=_rows([3, 1, 1], [3, 1, 1]), face=face, right=[H(0, 3, 9, 'base-1')])
    lcd = [PICTURE(8, 3, 14, 12, gm_road)]
    body.box((-16, 4.1, 3.5), (16, 28.4, 5.1), band, name='surround',
             front=[RR(1, 0, 30, 22, silver, r=2), F(6, 1, 18, 16, orange)] + lcd +
             [T(1, 18, 'GAME', orange, tiny=True), T(14, 18, 'MASTER', orange, tiny=True)])
    for sx in (-1, 1):
        body.box((sx * 8, 2.6, -6.6), (sx * 26.7, 29.7, -4.3), grey, name=f'lobe{sx}')
    dpad = parts.cross(body, 'dpad', -21.6, 7.5, 4.3, size=7, arm=2.4, h=0.6, colour='#9AA4A6', flat=False)
    btn_a = parts.button(body, 'btn_a', (16.3, 4.5, 4.3), (19.9, 8.1, 4.9), light, front=[BTN(0, 0, 'base', 4)])
    btn_b = parts.button(body, 'btn_b', (21.9, 7.7, 4.3), (25.5, 11.3, 4.9), light, front=[BTN(0, 0, 'base', 4)])
    cart = body.part('cart', (0, 24.7, -2.3))
    cart.box((-7.45, 16.5, -3.3), (7.45, 33, -1.3), '#6E787C', name='cart_shell',
             back=[LABEL(2, 2, 11, 10, bg='#F0E8D0', art=('#40A0D0', '#F0D030', '#C04040'))],
             top=[VENTS(1, 'c', 13, 1, 'base-1.2', period=2, vertical=True)])
    car = parts.pixels(body, 'car', ['.#.', '###', '.#.', '###'], {'#': '#3A403E'}, -2.5, 18, 5.1)

    def steer(u):
        return 9 * math.sin(2 * math.pi * 2 * u) * math.sin(math.pi * u)

    c = m.clip('focused', 4.4)
    c.slide(cart, 0.05, 0.8, (0, 7, 0), hold=0.15, ease_out='out_back', ease_back='in')
    c.squash(body, 0.85, 0.08, 0.3)
    c.curve(body, 'rotation', 1.0, 2.0, lambda u: (0, 0, steer(u)))
    c.curve(car, 'position', 1.0, 2.0, lambda u: (-0.45 * steer(u), 0, 0))
    for k in range(10):
        c.press(btn_a if k % 2 == 0 else btn_b, 1.05 + 0.19 * k, depth=0.5, dur=0.14, axis=(0, 0, -1))
    c.curve(dpad, 'rotation', 1.0, 2.0, lambda u: (0, 1.2 * steer(u), 0))
    c.hop(body, 3.2, dur=0.9, height=6, squash=0.2, spin=(0, 360, 0))
    return m


# -- Game Park's GP32 -------------------------------------------------------------------------------------------------
@card('gp32')
def gp32(mid):
    m = Model(mid, 'GP32', UPRIGHT, note='the white GP32 standing up, its big screen in the greige frame, the D-pad '
              'disc in its ring and A and B, its round grips behind; its focused clip flicks the SmartMedia card up '
              'out of its slot end over end and back, lights the power lamp, taps L and R in turn so the handheld '
              'rocks, and hops the figure on the colour screen')
    white, frame, btn, dark = '#E6E2D8', '#9C9480', '#8E8A7A', '#141515'
    body = m.part('body', (0, 0, 0))
    face = [C(6.5, 10, 4.8, '#D4CEC0'), BTN(7, 16, btn, 2), BTN(47, 16, btn, 2),
            DOTS(4, 21, 5, 5, '#B8B2A4', period=2), DOTS(47, 21, 5, 5, '#B8B2A4', period=2)]
    _rounded(body, 'shell', -28, 28, 0, 33, -4, 4, white, top=_rows(_insets(9.5), _insets(9.5)),
             bottom=_rows([3, 2, 1], [3, 2, 1]), face=face, right=[H(0, 3, 8, 'base-0.8')])
    _rounded(body, 'frame', -16.3, 16.3, 4.4, 30.4, -3.9, 4.5, frame, top=_rows([2, 1], [2, 1]),
             bottom=_rows([2, 1], [2, 1]),
             face=[R(2, 2, 29, 21, dark), SCREEN(3, 3, 27, 19, 'sky'), RR(8, 23, 17, 3, '#7A7466'),
                   H(11, 24, 11, '#C8C2B4')])
    body.box((-15.2, 1.1, -5.5), (15.2, 32.6, -4), white, name='rear', back=[R(4, 3, 22, 9, '#D0CABC')])
    for sx in (-1, 1):
        body.box((sx * 15.6, 17.5, -8.6), (sx * 26.2, 28.1, -4), white, name=f'grip{sx}')
    dpad = body.part('dpad', (-21.5, 23, 4))
    _disc(dpad, 'dpad', -21.5, 23, 4, 4.7, 3.0, '#B8B2A0', face=[H(1, 1, 4, 'base-1'), V(3, 0, 3, 'base-1')])
    btn_a = parts.button(body, 'btn_a', (21.1, 23.6, 4), (23.9, 26.4, 4.6), btn, front=[BTN(0, 0, 'base', 3)])
    btn_b = parts.button(body, 'btn_b', (18.2, 20.8, 4), (21, 23.6, 4.6), btn, front=[BTN(0, 0, 'base', 3)])
    l_btn = parts.button(body, 'l_btn', (-22, 33, -2.5), (-14, 33.7, 1.5), btn)
    r_btn = parts.button(body, 'r_btn', (14, 33, -2.5), (22, 33.7, 1.5), btn)
    lamp = parts.light(body, 'lamp', (-0.6, 33, 2), (0.6, 33, 3.2), '#FF4A3A', face='top')
    card_ = body.part('card', (0, 25, -4.75))
    card_.box((-7, 16.5, -4.9), (7, 33.6, -4.6), '#2A2C30', rim=False, name='card_shell',
              back=[R(1, 1, 12, 9, '#E8E4D8'), H(2, 3, 8, '#3060B0'), R(3, 13, 8, 3, '#C9A548')])
    hero = parts.pixels(body, 'hero', 'hero', {'#': '#E04830'}, -8, 17.4, 4.5)

    c = m.clip('focused', 4.4)
    c.pop(card_, 0.05, 1.1, (0, 22, 0), spin=(360, 0, 0))
    c.squash(body, 1.15, 0.1, 0.4)
    c.show(lamp, [(1.3, 4.35)], lamp.out)
    for k, t in enumerate((1.5, 1.85, 2.2, 2.55)):
        c.press(l_btn if k % 2 == 0 else r_btn, t, depth=0.5, dur=0.18)
        c.curve(body, 'rotation', t, 0.35, lambda u, s=(1 if k % 2 == 0 else -1): (0, 0, 5 * s * math.sin(math.pi * u)))
    c.curve(dpad, 'rotation', 2.8, 1.0, lambda u: (0, 12 * math.sin(2 * math.pi * u) * math.sin(math.pi * u), 0))
    c.path(hero, 2.8, 1.2, [(3, 0, 0), (6, 0, 0), (3, 0, 0)])
    for t in (2.95, 3.35):
        c.press(btn_a, t, depth=0.5, axis=(0, 0, -1))
        c.hop(hero, t + 0.02, dur=0.35, height=3.5, squash=0.0)
    c.press(btn_b, 3.15, depth=0.5, axis=(0, 0, -1))
    c.hop(body, 3.8, dur=0.55, height=3, squash=0.15)
    return m


# -- Tiger's Game.com -------------------------------------------------------------------------------------------------
@card('gamecom')
def gamecom(mid):
    m = Model(mid, 'Game.com', UPRIGHT, note='the Game.com standing up, silver over its charcoal band, its touch screen '
              'showing the menu, the stylus in its groove and a cartridge in its right end; its focused clip lifts '
              'the stylus out to tap the screen three times and slides it home, shoots the cartridge out of its slot '
              'and back, and runs along A, B, C and D')
    silver, band, ink, button = '#C8C8C6', '#46474B', '#202020', '#46454A'
    body = m.part('body', (0, 0, 0))
    pills = [DIAG(43, 13 + k, 9, '#DCDCDA') for k in range(2)] + [DIAG(43, 17 + k, 9, '#DCDCDA') for k in range(2)]
    taps = [(-0.25, 19.5), (-4.75, 22.5), (4.25, 16.5)]   # the stylus's taps on the screen (below)
    tapped = ((0.85, (1, 1)), (1.25, (0, 0)), (1.65, (2, 1)))   # when, and the icon under each tap
    paper, dots = '#9AA38C', '#545A4A'   # the LCD's two shades

    def screen(x, y, w, h, t=0.0, length=0.0):
        """The touch screen's menu: a title bar and six icons; while it plays, each icon the stylus taps lights up,
        the game starts after the third, the menu comes back while the cartridge is out and the game again once it's
        home, and the menu by the clip's end."""
        if length and (1.85 <= t < 2.5 or 3.45 <= t < length - 0.2):
            return [lambda cv: SCENES['lcd'](cv, x, y, w, h, pal=('#2E3328', dots, '#7A8470', paper), t=t,
                                             length=length)]
        ops = [R(x, y, w, h, paper), H(x, y, w, dots)]
        ops += [R(x + 2 + 6 * i, y + 2 + 5 * j, 3, 3, dots) for i in range(3) for j in range(2)]
        for at, (i, j) in tapped:
            if length and at <= t < at + 0.25:
                ops += [F(x + 1 + 6 * i, y + 1 + 5 * j, 5, 5, dots), R(x + 2 + 6 * i, y + 2 + 5 * j, 3, 3, paper)]
        return ops
    screen.moves = True

    face = [R(0, 21, 56, 11, band), R(40, 20, 16, 1, band), R(15, 5, 26, 15, '#A4A4A2'), H(15, 5, 26, '#8A8A88'),
            PICTURE(18, 6, 20, 13, screen)] + [
        T('c', 0, 'GAME.COM', ink), T('c', 23, 'TIGER', silver), DOTS(4, 4, 9, 5, '#8A8A88', period=2),
        C(8.5, 14.4, 4.3, 'base-0.8'),
        C(44.4, 5, 1.6, '#9A9A98')] + pills + [H(43, 21, 3, '#8A8A8E'), H(47, 21, 3, '#8A8A8E'),
                                              H(51, 21, 3, '#8A8A8E'), H(11, 25, 36, '#2A2A2E')]
    _rounded(body, 'shell', -28, 28, 0, 32, -2.8, 2.8, silver, top=_rows([2, 1], [2, 1]),
             bottom=_rows([2, 1], [2, 1]), face=face,
             right=[R(1, 0, 4, 13, '#202022'), R(1, 14, 4, 13, '#202022')])
    dpad = parts.cross(body, 'dpad', -19.5, 17.6, 2.8, size=6, arm=2, h=0.6, colour=button, flat=False)
    keys = [parts.button(body, f'btn_{n}', (x - 1.3, y - 1.3, 2.8), (x + 1.3, y + 1.3, 3.3), button,
                         front=[BTN(0, 0, 'base', 3)])
            for n, (x, y) in (('a', (16.8, 20.5)), ('b', (21.7, 22)), ('c', (17.3, 16.2)), ('d', (22.1, 17.6)))]
    power = parts.button(body, 'power', (15.9, 26.3, 2.8), (17.3, 27.7, 3.2), button)
    stylus = body.part('stylus', (0.6, 6.4, 2.8))
    stylus.box((-14.4, 5.4, 1.8), (15.6, 7.4, 3.8), '#36353A', name='stylus_pen',
               front=[H(0, 0, 30, 'base+1'), R(26, 0, 4, 2, '#5A5A60')])
    cart = body.part('cart', (23.6, 23.2, 0))
    cart.box((17.3, 16.6, -1.45), (30, 29.9, 1.45), '#2A2A2C', name='cart_shell',
             back=[LABEL(1, 2, 10, 9, bg='#E8E0D0', art=('#C03040', '#F0D040', '#2060A0'))],
             right=[VENTS(0, 1, 3, 11, 'base+0.8', period=2, vertical=True)])
    lamps = _tap_lamps(body, 'tap', taps, 2.8)

    c = m.clip('focused', 4.6)
    c.press(power, 0.0, depth=0.3, axis=(0, 0, -1))
    # the stylus held like a pen, its tip (its left end) on the screen: up out of the groove, three taps, home again
    c.tween(stylus, 'position', 0.25, 0.5, (5.5, 26.7, 1.6), ease='out_back')
    c.tween(stylus, 'rotation', 0.25, 0.5, (0, 0, 65), ease='out')
    for k, (t, move) in enumerate(zip((at for at, _ in tapped), (None, (-4.5, 3, 0), (9, -6, 0)))):
        if move:
            c.tween(stylus, 'position', t - 0.2, 0.15, move)
        c.press(stylus, t, depth=0.55, axis=(0, 0, -1), dur=0.16)
        c.show(lamps[k], [(t + 0.05, t + 0.2)], lamps[k].out)
    c.tween(stylus, 'position', 1.85, 0.5, (-10, -23.7, -1.6))
    c.tween(stylus, 'rotation', 1.85, 0.5, (0, 0, -65))
    c.squash(body, 2.35, 0.06, 0.3)
    c.slide(cart, 2.5, 0.9, (8, 0, 0), hold=0.2, ease_back='in')
    c.squash(body, 3.4, 0.08, 0.3)
    for k, key in enumerate(keys):
        c.press(key, 3.55 + 0.12 * k, depth=0.4, axis=(0, 0, -1), dur=0.16)
    c.curve(dpad, 'rotation', 3.5, 0.6, lambda u: (0, 14 * math.sin(2 * math.pi * u) * math.sin(math.pi * u), 0))
    c.hop(body, 4.05, dur=0.5, height=2.5, squash=0.12)
    return m


# -- the Arduboy ------------------------------------------------------------------------------------------------------
@card('arduboy')
def arduboy(mid):
    m = Model(mid, 'Arduboy', UPRIGHT, note='the credit-card-sized Arduboy standing up, its clear plate over the white '
              'board, the OLED, the black D-pad keys and the red A and B; its focused clip flips it over like a '
              'coin, slides it on, and runs a white figure along the OLED with the D-pad, jumping it with A')
    board, plate, black, red, gold = '#E4ECEA', '#A4AA98', '#0D0D0D', '#F2382D', '#C9A76B'
    body = m.part('body', (0, 0, 0))
    screws = [C(2.6, 41.4, 1, '#AA7A26'), C(25.4, 41.4, 1, '#AA7A26'), C(2.6, 2.6, 1, '#AA7A26'),
              C(25.4, 2.6, 1, '#AA7A26')]
    on, off = 1.15, 3.95   # the switch slides on and off (below)

    def oled(x, y, w, h, t=0.0, length=0.0):
        """The one-bit OLED: a runner's ground and two stars at rest; while it plays, dark until the switch goes on,
        a bar dropping in as the real one's logo does as it boots, then the ground runs, the stars drift and a block
        comes at the hero (the figure in front), who hops it; dark again when the switch goes off."""
        lit = '#E8F0FF'
        ops = [R(x, y, w, h, black)]
        if length and (0.15 <= t < on or off <= t < length - 0.12):
            return ops
        if length and on <= t < on + 0.4:
            return ops + [H(x + 2, y + min(3, int((t - on) * 16)), w - 4, lit)]
        s = video.loop_shift(t, length, w, 3.0) if length else 0
        ops += [H(x, y + h - 1, w, lit), P(x + (3 - s) % w, y + 2, lit), P(x + (12 - s) % w, y + 1, lit)]
        if length and 1.6 <= t < 2.7:
            bx = round(16 - 18 * (t - 1.6) / 1.1)   # under the hero as it hops (A, at 1.95)
            ops += [P(x + bx + i, y + h - 2 - j, lit) for i in range(2) for j in range(2) if 0 <= bx + i < w]
        return ops
    oled.moves = True

    face = [R(0, 0, 28, 44, board), H(3, 30, 8, '#C8D0CE'), V(20, 28, 8, '#C8D0CE'), H(14, 38, 10, '#C8D0CE'),
            R(5, 3, 18, 12, '#1F252B'), PICTURE(6, 5, 16, 8, oled), T(1, 16, 'ARDUBOY', gold),
            R(14, 33, 4, 4, '#1A1A1A'), R(11, 41, 6, 3, '#9A9A9A')] + screws
    body.box((-14, 0, 0.3), (14, 44, 1.5), plate, name='plate', front=face, rim=False)
    body.box((-14, 0, -0.9), (14, 44, 0.3), board, name='board', rim=False)
    body.box((-14, 0, -1.4), (14, 44, -0.9), '#CDCECA', name='back', rim=False,
             back=[VENTS(0, 0, 28, 44, 'base+0.4', period=3), T('c', 29, 'ARDUBOY', '#8A8C88')] + screws)
    keys = {}
    for n, (x, y) in (('up', (-6.8, 21.2)), ('down', (-6.8, 13.2)), ('left', (-10.8, 17.2)), ('right', (-2.8, 17.2))):
        keys[n] = parts.button(body, f'key_{n}', (x - 1.8, y - 1.8, 1.5), (x + 1.8, y + 1.8, 2.1), black,
                               front=[BTN(0, 0, '#2A2A2A', 4)])
    btn_a = parts.button(body, 'btn_a', (2.4, 13.6, 1.5), (6.4, 17.6, 2.3), red, front=[BTN(0, 0, 'base', 4)])
    btn_b = parts.button(body, 'btn_b', (7.4, 17.2, 1.5), (11.4, 21.2, 2.3), red, front=[BTN(0, 0, 'base', 4)])
    switch = body.part('switch', (-7, 44, 0))
    switch.box((-8, 44, -0.5), (-6, 44.6, 0.5), '#2A2A2A', rim=False, name='switch_knob')
    hero = parts.pixels(body, 'hero', 'hero', {'#': '#E8F0FF'}, -6, 37, 1.5, depth=0.25)

    c = m.clip('focused', 4.2)
    c.hop(body, 0.0, dur=1.05, height=10, squash=0.2, spin=(0, 360, 0))
    c.tween(switch, 'position', on, 0.12, (1.4, 0, 0))
    c.tween(switch, 'position', off, 0.12, (-1.4, 0, 0))
    c.presses(keys['right'], (1.35, 1.6, 1.85, 2.1), depth=0.4, axis=(0, 0, -1), dur=0.16)
    c.path(hero, 1.35, 1.9, [(3, 0, 0), (6, 0, 0), (9, 0, 0), (5, 0, 0)])
    c.press(btn_a, 1.95, depth=0.5, axis=(0, 0, -1))
    c.hop(hero, 1.97, dur=0.4, height=4, squash=0.0)
    c.presses(keys['left'], (2.55, 2.8, 3.05), depth=0.4, axis=(0, 0, -1), dur=0.16)
    c.press(btn_b, 2.7, depth=0.5, axis=(0, 0, -1))
    c.presses(keys['up'], (2.45,), depth=0.4, axis=(0, 0, -1), dur=0.16)
    c.presses(keys['down'], (3.2,), depth=0.4, axis=(0, 0, -1), dur=0.16)
    c.hop(body, 3.4, dur=0.5, height=2.5, squash=0.14)
    return m


# -- Nokia's N-Gage ---------------------------------------------------------------------------------------------------
def _columns(part, name, cols, w, h, x0, top_y, z0, z1, colour, face, back=()):
    """A slab facing +z made of upright columns (x0, x1, y0, y1), for an outline curved along its top or bottom:
    face= paints the whole front (w x h, x from x0, y down from top_y) across them, with the outline's rim, and back=
    the whole back the same way (as seen from behind, x from the right end)."""
    def rim(cv):
        for c0, c1, y0, y1 in cols:
            for x in range(round(c0 - x0), round(c1 - x0)):
                r0, r1 = round(top_y - y1), round(top_y - y0) - 1
                cv.put(x, r0, shade(cv.get(x, r0), 1.0))
                cv.put(x, r1, shade(cv.get(x, r1), -1.0))
        for k, sign in ((0, 0.5), (-1, -0.6)):
            c0, c1, y0, y1 = cols[k]
            x = round(c0 - x0) if k == 0 else round(c1 - x0) - 1
            for r in range(round(top_y - y1), round(top_y - y0)):
                cv.put(x, r, shade(cv.get(x, r), sign))
    ops = list(face) + [rim]
    for k, (c0, c1, y0, y1) in enumerate(cols):
        part.box((c0, y0, z0), (c1, y1, z1), colour, name=f'{name}{k}', rim=False,
                 front=[_window(ops, w, h, round(c0 - x0), round(top_y - y1))],
                 back=[_window(back, w, h, round(x0 + w - c1), round(top_y - y1))])


@card('ngage')
def ngage(mid):
    m = Model(mid, 'N-Gage', UPRIGHT, note='the first N-Gage standing up, its taco curve, the silver panel round the '
              'portrait screen, the D-pad disc and the keypad fanning round the right; its focused clip rings it, the '
              'call key blinking as it buzzes, turns it edge-on for a call the way it was held to the ear, then mashes '
              '5 and 7 as a ship climbs the screen')
    frame, panel, key, bronze = '#45474B', '#AEB1B6', '#DCDCD6', '#86633A'
    body = m.part('body', (0, 0, 0))
    cols = [(-28, -25.5, 8, 26), (-25.5, -20, 4.5, 28.2), (-20, -10, 1.2, 29), (-10, 10, 0, 29), (10, 20, 1.2, 29),
            (20, 25.5, 4.5, 28.2), (25.5, 28, 8, 26)]
    keypad = [(42.3, 5.9), (46.1, 5.2), (50.2, 4.8), (42.7, 9.5), (51.1, 9.3), (47.2, 13.5), (51.5, 13.9),
              (42.5, 17.2), (46.6, 17.6), (50.3, 18.3)]
    face = [R(11, 0, 34, 17, panel), R(12, 17, 32, 3, panel), R(14, 20, 28, 2, panel), R(17, 22, 22, 2, panel),
            R(21, 24, 14, 2, panel), DOTS(12, 2, 5, 14, '#9A9DA2', period=2), DOTS(40, 2, 5, 14, '#9A9DA2', period=2),
            R(18, 0, 20, 23, '#101012'), R(20, 23, 16, 2, '#101012'), R(23, 25, 10, 1, '#101012'),
            T('c', 0, 'NOKIA', '#C8C8C8'), SCREEN(21, 5, 14, 14, 'space'),
            T('c', 20, 'NGAGE', '#C8C8C8'), R(2, 3, 14, 11, '#5D5E63'), R(16, 5, 1, 7, '#5D5E63'),
            R(11, 2, 5, 2, '#3D7145'), R(40, 2, 5, 2, '#955843'), R(4, 16, 3, 2, key), R(8, 15, 3, 2, key),
            R(12, 14, 3, 2, key), R(10, 21, 3, 2, key), R(14, 20, 3, 2, key), R(40, 20, 3, 2, key),
            R(44, 21, 3, 2, key), C(46.9, 9.3, 2.2, bronze), C(42.8, 13.3, 2.2, bronze)]
    face += [R(round(x) - 1, round(y) - 1, 3, 2, key) for x, y in keypad]
    face += [P(round(x), round(y) - 1, '#4A4A4A') for x, y in keypad]
    rear = [R(0, 0, 56, 29, '#6B6D6C'), RR(14, 3, 28, 19, '#5E605F'), T('c', 9, 'NGAGE', '#3A3C3E'),
            DOTS(6, 8, 5, 9, '#3A3C3E', period=2), DOTS(45, 8, 5, 9, '#3A3C3E', period=2)]
    _columns(body, 'shell', cols, 56, 29, -28, 29, -4.25, 4.25, frame, face, back=rear)
    body.box((23.4, 28.2, -1), (25.4, 28.8, 1), '#2A2A2E', rim=False, name='power_key')
    disc = body.part('disc', (-18.4, 20.9, 4.25))
    _disc(disc, 'disc', -18.4, 20.9, 4.25, 4.95, 3.9, '#D3D3D3', face=[H(1, 2, 6, 'base-1'), V(3, 0, 4, 'base-1')])
    key5 = parts.button(body, 'key5', (17.4, 18.7, 4.25), (20.4, 20.7, 4.75), key, front=[P(1, 0, '#4A4A4A')])
    key7 = parts.button(body, 'key7', (13.3, 14.7, 4.25), (16.3, 16.7, 4.75), key, front=[P(1, 0, '#4A4A4A')])
    ring = parts.light(body, 'ring', (-17, 25.5, 0), (-12.6, 27.5, 4.25), '#7CFF8A')
    ship = parts.pixels(body, 'ship', 'ship', {'#': '#F0F0F0'}, -2.5, 15.5, 4.25)

    c = m.clip('focused', 4.8)
    c.show(ring, [(0.0, 0.18), (0.3, 0.48), (0.6, 0.78)], ring.out)
    _buzz(c, body, 0.0, 0.85)
    # sidetalking: turned edge-on, as it was held to the ear for a call, chatting, and back
    c.tween(body, 'rotation', 0.95, 0.45, (0, -90, 0), ease='out_back')
    c.wiggle(body, 1.45, 0.9, amp=(0, 0, 5), cycles=2.5)
    c.tween(body, 'rotation', 2.4, 0.45, (0, 90, 0), ease='out_back')
    c.path(ship, 2.95, 1.3, [(0, 4, 0), (-2, 8, 0), (2, 11, 0), (0, 6, 0)])
    c.presses(key5, (3.0, 3.3, 3.6, 3.9), depth=0.35, axis=(0, 0, -1), dur=0.14)
    c.presses(key7, (3.15, 3.45, 3.75), depth=0.35, axis=(0, 0, -1), dur=0.14)
    c.curve(disc, 'rotation', 2.95, 1.2, lambda u: (12 * math.sin(4 * math.pi * u) * math.sin(math.pi * u), 0, 0))
    c.hop(body, 4.15, dur=0.55, height=2.5, squash=0.14)
    return m


# -- Watara's Supervision ---------------------------------------------------------------------------------------------
SV_GREENS = ('#2E3816', '#5C6A2A', '#92A042', '#BECA68')


@card('supervision')
def supervision(mid):
    m = Model(mid, 'Supervision', UPRIGHT, note='the original two-piece Supervision standing up, its controls below and '
              'its screen unit on the black bellows neck, a cartridge in the top of its back; its focused clip pops '
              'the cartridge out in a spin, lights the power lamp, tilts the screen back on its bellows while A and '
              'B are played, then nods it to the beat')
    case, key, turquoise = '#8E8E91', '#151517', '#58CDB8'
    body = m.part('body', (0, 0, 0))
    controls = [R(13, 2, 4, 1, key), R(19, 2, 4, 1, key), H(5, 14, 12, '#ECECEC'), H(5, 16, 9, '#ECECEC'),
                DOTS(19, 13, 7, 5, '#5A5A5E', period=2),
                P(2, 13, turquoise), H(2, 14, 2, turquoise), H(2, 15, 3, turquoise)]
    _rounded(body, 'controls', -14.5, 14.5, 0, 23, -3.5, 3.5, case, top=[(1, 1)],
             bottom=_rows(_insets(10.4), _insets(10.4)), face=controls, right=[H(0, 2, 7, 'base-1')])
    neck = body.part('neck', (0, 23, 0))
    ribs = [VENTS(0, 0, 23, 2, 'base+1.2', period=2)]
    neck.box((-11.3, 23, -2.6), (11.3, 24.5, 2.6), key, name='bellows_a', front=ribs, right=ribs)
    neck.box((-10.6, 24.5, -2.4), (10.6, 26, 2.4), key, name='bellows_b', front=ribs, right=ribs)
    neck.box((-11.3, 26, -2.6), (11.3, 27.5, 2.6), key, name='bellows_c', front=ribs, right=ribs)
    unit = neck.part('unit', (0, 27.5, 0))
    screen = [RR(2, 2, 29, 22, key), H(3, 4, 6, turquoise), H(10, 4, 17, '#B8B8B8'), H(28, 4, 3, turquoise),
              SCREEN(8, 6, 18, 15, 'lcd', pal=SV_GREENS), H(3, 22, 9, '#D8D8D8'), LED(28, 16, '#3A1010')]
    _rounded(unit, 'unit', -16.5, 16.5, 27.5, 54.5, -3.75, 3.75, case, top=_rows([2, 1], [2, 1]),
             bottom=_rows([2, 1], [2, 1]), face=screen, right=[H(0, 2, 7, 'base-1')])
    lamp = parts.light(unit, 'lamp', (11.5, 37.5, 0), (12.5, 38.5, 3.75), '#FF4030')
    dpad = body.part('dpad', (-6.2, 16.2, 3.5))
    dpad.box((-8.95, 13.45, 3.5), (-3.45, 18.95, 4.5), key, name='dpad_diamond', rot=(0, 0, 45),
             origin=(-6.2, 16.2, 4), front=[H(1, 2, 4, '#3A3A3E'), V(2, 1, 4, '#3A3A3E')], rim=False)
    btn_b = parts.button(body, 'btn_b', (1.1, 12.1, 3.5), (4.9, 15.9, 4.4), turquoise, front=[BTN(0, 0, 'base', 4)])
    btn_a = parts.button(body, 'btn_a', (6.85, 14.5, 3.5), (10.65, 18.3, 4.4), turquoise, front=[BTN(0, 0, 'base', 4)])
    cart = unit.part('cart', (0, 49, -2))
    cart.box((-8, 41.8, -3.2), (8, 58, -0.9), '#2A2C30', name='cart_shell',
             back=[LABEL(2, 2, 12, 9, bg='#F0E8D0', art=('#40A040', '#F0D040', '#3050A0'))],
             top=[VENTS(1, 'c', 14, 1, 'base-1.2', period=2, vertical=True)])
    hero = parts.pixels(unit, 'hero', 'hero', {'#': SV_GREENS[0]}, -4, 41.5, 3.75)

    def back(u):
        return -16 * math.sin(math.pi * u) ** 2

    c = m.clip('focused', 4.6)
    c.pop(cart, 0.05, 0.95, (0, 15, 0), spin=(0, 360, 0))
    c.squash(unit, 1.0, 0.1, 0.35)
    c.show(lamp, [(1.15, 4.5)], lamp.out)
    c.curve(neck, 'rotation', 1.3, 1.1, lambda u: (back(u) / 2, 0, 0))
    c.curve(unit, 'rotation', 1.3, 1.1, lambda u: (back(u) / 2, 0, 0))
    for t in (1.45, 1.8, 2.15):
        c.press(btn_a, t, depth=0.5, axis=(0, 0, -1))
        c.hop(hero, t + 0.02, dur=0.32, height=3, squash=0.0)
    c.presses(btn_b, (1.62, 1.98), depth=0.5, axis=(0, 0, -1))
    c.curve(dpad, 'rotation', 1.4, 1.0, lambda u: (12 * math.sin(4 * math.pi * u) * math.sin(math.pi * u), 0, 0))
    for k in range(4):
        t = 2.5 + 0.32 * k
        c.curve(unit, 'rotation', t, 0.3, lambda u: (7 * math.sin(math.pi * u), 0, 0))
        c.curve(neck, 'rotation', t, 0.3, lambda u: (3 * math.sin(math.pi * u), 0, 0))
    c.hop(body, 3.9, dur=0.55, height=2.5, squash=0.14)
    return m


# -- Valve's Steam Deck -----------------------------------------------------------------------------------------------
@card('steam')
def steam_deck(mid):
    m = Model(mid, 'Steam Deck', UPRIGHT, note='the first Steam Deck, the LCD model, standing up: its screen between '
              'the D-pad, sticks and trackpads, ABXY, STEAM and its grips behind; its focused clip picks it up and '
              'tilts it to the player, presses STEAM and A, plays the sticks and pulls R2 as the figure runs, rumbles '
              'it, and puts it down')
    case, button, legend, glass = '#34353A', '#1D1D20', '#E8E8EA', '#0E0F11'
    body = m.part('body', (0, 0, 0))
    pad = '#4A4B51'
    face = [R(13, 1, 36, 22, glass), SCREEN(15, 2, 32, 20, 'sky'), RR(6, 9, 7, 7, pad), RR(50, 9, 7, 7, pad),
            H(7, 9, 5, '#5E5F66'), H(51, 9, 5, '#5E5F66'), C(9.7, 4.8, 2.9, button), C(52.3, 4.8, 2.9, button),
            BTN(57, 1, button, 2), BTN(55, 3, button, 2), BTN(59, 3, button, 2), P(57, 1, legend), P(55, 3, legend),
            P(59, 3, legend), R(6, 1, 2, 1, button), R(54, 1, 2, 1, button), R(50, 16, 3, 2, button),
            P(51, 16, legend), VENTS(7, 19, 5, 2, '#141416', period=2, vertical=True),
            VENTS(50, 19, 5, 2, '#141416', period=2, vertical=True)]
    _rounded(body, 'shell', -31, 31, 0, 24, -2, 2, case, top=_rows([3, 1, 1], [3, 1, 1]),
             bottom=_rows([5, 3, 2, 1, 1], [5, 3, 2, 1, 1]), face=face, right=[H(0, 2, 4, 'base-1')])
    for sx in (-1, 1):
        body.box((sx * 23, 3, -7.9), (sx * 31, 18, -2), case, name=f'grip{sx}')
        body.box((sx * 24.5, 0.6, -7), (sx * 29.5, 3, -2), case, name=f'grip_foot{sx}')
    dpad = parts.cross(body, 'dpad', -27.2, 20.2, 2, size=4.6, arm=1.6, h=0.4, colour=button, flat=False)
    btn_a = parts.button(body, 'btn_a', (26.4, 17.5, 2), (28.2, 19.3, 2.4), button, front=[P(0, 0, legend)])
    steam = parts.button(body, 'steam', (-22, 6.4, 2), (-18.6, 7.8, 2.4), button, front=[P(1, 0, legend)])
    sticks = []
    for sx in (-1, 1):
        x = sx * 21.3
        st = body.part(f'stick{sx}', (x, 19.2, 2))
        st.box((x - 1.1, 18.1, 2), (x + 1.1, 20.3, 3.2), button, rim=False, name=f'stick{sx}_post')
        st.box((x - 1.7, 17.5, 3.2), (x + 1.7, 20.9, 4.1), '#3C3D42', rim=False, name=f'stick{sx}_cap',
               front=[R(1, 1, 2, 2, '#55565C'), P(1, 1, '#7A7B82')])
        sticks.append(st)
    bumpers, triggers = [], []
    for sx in (-1, 1):
        bumpers.append(parts.button(body, f'bumper{sx}', (min(sx * 21.7, sx * 29.5), 24, -1.8),
                                    (max(sx * 21.7, sx * 29.5), 24.6, 1.2), button))
        trig = body.part(f'trigger{sx}', (sx * 27, 23, -1.8))
        trig.box((min(sx * 24, sx * 29.9), 21.5, -5.5), (max(sx * 24, sx * 29.9), 25.2, -1.8), case,
                 name=f'trigger{sx}_blade')
        triggers.append(trig)
    hero = parts.pixels(body, 'hero', 'hero', {'#': '#D03030'}, -6, 12, 2)

    c = m.clip('focused', 4.8)
    c.tween(body, 'position', 0.0, 0.45, (0, 4, 2), ease='out_back')
    c.tween(body, 'rotation', 0.0, 0.45, (14, 0, 0), ease='out_back')
    c.press(steam, 0.55, depth=0.35, axis=(0, 0, -1))
    c.press(btn_a, 0.85, depth=0.35, axis=(0, 0, -1))
    c.curve(sticks[0], 'rotation', 1.0, 1.5, _stir(24))
    c.curve(sticks[1], 'rotation', 1.1, 1.4, lambda u: (20 * math.sin(math.pi * u) * math.sin(6 * math.pi * u), 0, 0))
    c.path(hero, 1.0, 1.6, [(4, 0, 0), (8, 2, 0), (4, 0, 0)])
    c.presses(dpad, (1.2, 1.5), depth=0.3, axis=(0, 0, -1))
    c.curve(triggers[1], 'rotation', 1.7, 0.5, _bump((14, 0, 0)))
    c.curve(triggers[0], 'rotation', 2.0, 0.45, _bump((14, 0, 0)))
    c.press(bumpers[1], 2.3, depth=0.3)
    c.press(bumpers[0], 2.45, depth=0.3)
    c.shake(body, 2.6, 0.5, amp=(0.5, 0.25, 0), cycles=12)
    c.tween(body, 'position', 3.3, 0.5, (0, -4, -2))
    c.tween(body, 'rotation', 3.3, 0.5, (-14, 0, 0))
    c.squash(body, 3.8, 0.1, 0.4)
    return m


# -- devices for systems with no hardware of one maker ----------------------------------------------------------------
@card('palm')
def palm(mid):
    m = Model(mid, 'Palm OS', UPRIGHT, note='an unbranded PalmPilot-style PDA standing up: charcoal, its screen showing '
              'the launcher above the Graffiti area, its round application buttons and the stylus in its silo; its '
              'focused clip draws the stylus up out of the silo, writes a letter in the Graffiti box, taps an icon on '
              'the screen and puts the stylus home')
    body_c, lcd, silk, ink, button = '#323136', '#9AA59A', '#8B8D88', '#4E5446', '#2C2C31'
    body = m.part('body', (0, 0, 0))
    tapped, opened, home = 2.52, 2.7, 3.9   # the stylus's tap on the middle icon (below), its page, the launcher again

    def screen(x, y, w, h, t=0.0, length=0.0):
        """The launcher: its title bar and nine icons; while it plays, the middle icon lights up as the stylus taps
        it and opens its page, a memo's lines, and the launcher comes back before the clip ends."""
        if length and opened <= t < home:
            return [R(x, y, w, h, lcd), R(x, y, 14, 2, '#22241E')] + [H(x + 1, y + 4 + 2 * k, w - 3 - (k * 5) % 7, ink)
                                                                     for k in range(7)]
        ops = [R(x, y, w, h, lcd), R(x, y, 9, 2, '#22241E')]
        ops += [R(x + 2 + 6 * i, y + 3 + 6 * j, 3, 3, ink) for i in range(3) for j in range(3)]
        if length and tapped <= t < opened:
            ops += [F(x + 7, y + 8, 5, 5, ink), R(x + 8, y + 9, 3, 3, lcd)]
        return ops
    screen.moves = True

    face = [R(4, 4, 24, 30, '#1A1C1A'), PICTURE(5, 5, 22, 20, screen),
        F(9, 26, 14, 7, silk), V(16, 27, 5, silk), C(6.5, 27.5, 1, silk), C(6.5, 31.5, 1, silk), C(25.5, 27.5, 1, silk),
        C(25.5, 31.5, 1, silk), BTN(9, 37, button, 4), BTN(19, 37, button, 4), R(14, 37, 4, 1, '#4A4A52'),
        R(14, 39, 4, 1, '#4A4A52'), P(11, 38, '#9A9A9A'), P(21, 38, '#9A9A9A'), R(0, 42, 32, 4, '#201D1B'),
        R(4, 41, 24, 1, '#201D1B'), H(2, 1, 28, 'base+0.6')]
    _rounded(body, 'shell', -16, 16, 0, 46, -3.3, 3.3, body_c, top=_rows([2, 1], [2, 1]),
             bottom=_rows([2, 1], [2, 1]), face=face, right=[H(0, 2, 7, 'base-1')])
    datebook = parts.button(body, 'datebook', (-13.9, 6, 3.3), (-10.1, 9.8, 3.8), button, front=[BTN(0, 0, 'base', 4),
                                                                                                P(2, 1, '#9A9A9A')])
    memo = parts.button(body, 'memo', (9.6, 6, 3.3), (13.4, 9.8, 3.8), button, front=[BTN(0, 0, 'base', 4),
                                                                                     P(2, 1, '#9A9A9A')])
    power = parts.button(body, 'power', (-15.6, 6.6, 3.3), (-13.9, 9, 3.7), '#22A596')
    stylus = body.part('stylus', (14.5, 31.4, -0.6))
    stylus.box((13.5, 16, -1.6), (15.5, 46.8, 0.4), '#1A1A1E', name='stylus_pen', rim=False,
               front=[R(0, 0, 2, 4, '#4A4A50')], right=[R(0, 0, 2, 4, '#4A4A50')])
    tap = parts.light(body, 'tap', (-2.6, 29, 2.3), (-1.4, 30.2, 3.3), '#E8F0E0')
    # the stylus held like a pen, its tip on the Graffiti box: out of the silo, forward, tipped over and down
    moves = [(0.3, 0.45, (0, 32, 0), None, 'out'), (0.75, 0.2, (0, 0, 5), None, 'inout'),
             (0.95, 0.5, (-5.67, -34.3, 0), (0, 0, -35), 'out_back')]

    c = m.clip('focused', 4.6)
    c.press(power, 0.0, depth=0.3, axis=(0, 0, -1))
    for t, dur, move, turn, ease in moves:
        c.tween(stylus, 'position', t, dur, move, ease=ease)
        if turn:
            c.tween(stylus, 'rotation', t, dur, turn, ease=ease)
    c.path(stylus, 1.5, 0.75, [(-1.5, 1, 0), (1, 2.5, 0), (2, -0.5, 0), (0.5, 1.5, 0)])
    c.tween(stylus, 'position', 2.3, 0.15, (-2, 13, 0))
    c.press(stylus, 2.5, depth=0.12, axis=(0, 0, -1), dur=0.15)
    c.show(tap, [(tapped, opened)], tap.out)
    c.tween(stylus, 'position', 2.7, 0.15, (2, -13, 0))
    for k, (t, dur, move, turn, ease) in enumerate(reversed(moves)):
        start = 2.9 + 0.5 * k
        c.tween(stylus, 'position', start, dur, tuple(-v for v in move))
        if turn:
            c.tween(stylus, 'rotation', start, dur, tuple(-v for v in turn))
    c.squash(body, 4.05, 0.06, 0.3)
    c.press(datebook, 4.15, depth=0.3, axis=(0, 0, -1))
    c.press(memo, 4.3, depth=0.3, axis=(0, 0, -1))
    return m


@card('lcdgames')
def lcd_games(mid):
    m = Model(mid, 'LCD Handheld Games', UPRIGHT, note='an unbranded dedicated LCD handheld standing up, its printed art '
              'panel round the LCD of a made-up racing game, the red D-pad and action bars on their blue bosses; its '
              'focused clip plays the LCD as its segments do, the oncoming car jumping down its lane and the player '
              'blinking lane to lane to dodge it, the D-pad rocking with each move')
    shell, boss, red, lcd, seg = '#E0E0E0', '#396DAF', '#B3382F', '#A9AE9A', '#16181A'
    ghost = '#9CA190'
    car = ['.#.', '###', '.#.', '###']
    body = m.part('body', (0, 0, 0))
    cut = [R(4 + k, 22 + k, 46 - 2 * k, 1, '#2A60A0') for k in range(5)]
    ghosts = [S(c0, r0, car, {'#': ghost}) for c0 in (19, 26, 33) for r0 in (12, 17, 21)]
    face = [GRAD(4, 2, 46, 20, '#F08030', '#2A60A0', steps=5)] + cut + [
        T('c', 3, 'REDLINE', '#FFF0A0'), H(18, 9, 18, '#FFE0A0'), R(4, 14, 11, 8, '#2A70C0'),
        R(39, 14, 11, 8, '#2A70C0'), V(8, 13, 7, '#3A2A1A'), R(6, 11, 5, 2, '#30A040'), V(45, 13, 7, '#3A2A1A'),
        R(43, 11, 5, 2, '#30A040'), R(16, 11, 22, 15, lcd), V(23, 12, 13, '#B8BCA8'),
        V(30, 12, 13, '#B8BCA8')] + ghosts + [
        R(17, 29, 20, 4, '#246042'), R(19, 31, 3, 1, '#979295'), R(23, 31, 3, 1, '#979295'), R(27, 31, 3, 1, '#979295'),
        P(35, 31, '#101010'), VENTS(19, 37, 16, 4, '#9A9A9A', period=2)]
    _rounded(body, 'shell', -27, 27, 0, 43, -4, 4, shell, top=_rows([2, 1], [2, 1]), bottom=_rows([2, 1], [2, 1]),
             face=face, right=[H(0, 3, 8, 'base-1')])
    for sx in (-1, 1):
        _disc(body, f'boss{sx}', sx * 18.5, 8.9, 4, 4.85, 6.4, boss)
    dpad = parts.cross(body, 'dpad', -18.5, 8.9, 4.85, size=9, arm=3.2, h=0.7, colour=red, flat=False)
    bars = [parts.button(body, f'bar{k}', (14.9, y - 1.05, 4.85), (22.1, y + 1.05, 5.55), red) for k, y in
            enumerate((11.2, 6.6))]
    start = parts.button(body, 'start', (3.6, 11.6, 4), (6.4, 12.6, 4.4), '#979295')
    # the LCD's segments: the player's car in each lane (the middle lit at rest), and the oncoming car
    players = [parts.pixels(body, f'player{k}', car, {'#': seg}, x - 1.5, 21, 4 if k == 1 else 3.6, depth=0.3)
               for k, x in enumerate((-7, 0, 7))]
    oncoming = parts.pixels(body, 'oncoming', car, {'#': seg}, -1.5, 31, 4, depth=0.3)
    up = (0, 0, 0.45)

    c = m.clip('focused', 4.4)
    c.press(start, 0.0, depth=0.3, axis=(0, 0, -1))
    # held jumps, as an LCD's segments switch: the oncoming car down its lane, the player out of its way and back
    for t0, side in ((0.3, 0), (2.4, 2)):
        c.step(oncoming, 'position', t0 + 0.3, (0, -4.5, 0))
        c.step(oncoming, 'position', t0 + 0.9, (0, -9, 0))
        c.step(oncoming, 'position', t0 + 1.5, (0, 0, 0))
        c.hide(players[1], [(t0 + 0.6, t0 + 1.5)])
        c.show(players[side], [(t0 + 0.6, t0 + 1.5)], up)
        c.curve(dpad, 'rotation', t0 + 0.55, 0.25, _bump((0, 14 if side == 0 else -14, 0)))
        c.curve(dpad, 'rotation', t0 + 1.45, 0.25, _bump((0, -14 if side == 0 else 14, 0)))
        c.shake(body, t0 + 0.9, 0.3, amp=(0.35, 0, 0), cycles=4)
    c.hide(oncoming, [(1.8, 2.4), (3.9, 4.25)])
    c.presses(bars[0], (1.0, 1.3, 3.1), depth=0.4, axis=(0, 0, -1), dur=0.14)
    c.presses(bars[1], (1.15, 3.25, 3.4), depth=0.4, axis=(0, 0, -1), dur=0.14)
    c.hop(body, 3.85, dur=0.45, height=2.5, squash=0.14)
    return m


# -- the phones: a keypad builder and the buzz shared by J2ME's and Symbian's -----------------------------------------
def _keypad(part, cols, rows, size, z0, z1, colour, ink, pressable=()):
    """A phone's twelve keys as boxes on a face (cols: x middles, or (x, width) for a column of its own width; rows:
    y middles, top row first), each with its legend's dot; the keys named in pressable ('1' to '9', '*', '0', '#')
    are parts of their own. Returns {name: part}."""
    names = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']
    out = {}
    for j, y in enumerate(rows):
        for i, col in enumerate(cols):
            x, w = col if isinstance(col, tuple) else (col, size[0])
            n = names[3 * j + i]
            frm, to = (x - w / 2, y - size[1] / 2, z0), (x + w / 2, y + size[1] / 2, z1)
            legend = [P(round(w / 2) - 1, 0, ink)]
            if n in pressable:
                out[n] = parts.button(part, f'key{n.replace("*", "s").replace("#", "h")}', frm, to, colour,
                                      front=legend)
            else:
                part.box(frm, to, colour, rim=False, name=f'key{3 * j + i}', front=legend)
    return out


@card('j2me')
def j2me(mid):
    m = Model(mid, 'J2ME', UPRIGHT, note='an unbranded candybar keypad phone standing up, its silver front plate, the '
              'screen, the soft and navi keys and the twelve keys; its focused clip rings it, buzzing it across the '
              'table and lighting its screen, answers on the green key, then plays a snake game on 2, 4, 6 and 8')
    shell, plate, key, ink = '#2A2620', '#C8C2B8', '#D2CDC4', '#1F2227'
    body = m.part('body', (0, 0, 0))
    _rounded(body, 'shell', -10, 10, 0, 46, -4.5, 4.5, shell, top=_rows([3, 2, 1], [3, 2, 1]),
             bottom=_rows([2, 1], [2, 1]), right=[H(0, 2, 9, 'base-1')])
    answered, playing, home = 1.05, 1.3, 3.1   # the call key, the game, the navi key (below)

    def screen(x, y, w, h, t=0.0, length=0.0):
        """The phone's screen: its home screen with the time at rest; while it plays, a call coming in as it rings,
        then a snake game's field while 2, 4, 6 and 8 steer the snake (the figure in front), and home again from the
        navi key."""
        if length and t < answered:
            ring = [] if video.blink(t, length, 0.3) else [V(x + 1, y + 2, 3, '#80E0A0'),
                                                           V(x + 10, y + 2, 3, '#80E0A0')]
            return [R(x, y, w, h, '#14284A'), R(x + 4, y + 2, 4, 1, '#FFFFFF'), R(x + 3, y + 3, 2, 2, '#FFFFFF'),
                    R(x + 7, y + 3, 2, 2, '#FFFFFF'), R(x + 3, y + 8, 6, 2, '#2E8B57')] + ring
        if length and playing <= t < home:
            return [R(x, y, w, h, '#A8C070'), F(x, y, w, h, '#2A3A10'), P(x + 9, y + 3, '#2A3A10')]
        return [GRAD(x, y, w, h, '#2A60C0', '#80C0F0', 4), T(x + 2, y + 3, '12', '#FFFFFF'),
                H(x + 3, y + 9, 6, '#E8F0F8'), V(x + 1, y + 1, 2, '#FFFFFF'), V(x + 2, y + 2, 1, '#FFFFFF'),
                R(x + 10, y + 1, 1, 2, '#FFFFFF')]
    screen.moves = True

    face = [R(6, 2, 4, 1, '#3A3630'), R(1, 9, 14, 13, '#100C10'), PICTURE(2, 10, 12, 12, screen)] + [
        R(1, 24, 4, 2, key), R(11, 24, 4, 2, key), R(1, 26, 4, 2, '#2E8B57'), R(11, 26, 4, 2, '#C0282D'),
        F(5, 29, 6, 11, '#ECE8E0')]
    _rounded(body, 'plate', -8, 8, 1.5, 45.5, 3.9, 4.86, plate, top=_rows([3, 2, 1], [3, 2, 1]),
             bottom=_rows([2, 1], [2, 1]), face=face)
    body.box((-3.6, 38.5, 4.86), (3.6, 42.1, 5.56), plate, name='badge', front=[H(1, 1, 5, 'base+1')])
    navi = parts.button(body, 'navi', (-2.5, 17.1, 4.86), (2.5, 21.6, 5.36), key, front=[F(0, 0, 5, 5, 'base-1'),
                                                                                          P(2, 2, 'base-1.5')])
    call = parts.button(body, 'call', (-7.5, 17.6, 4.86), (-3.5, 19.4, 5.2), '#2E8B57')
    keys = _keypad(body, [-6.5, (0, 5), 6.5], [14.85, 12.4, 9.9, 7.4], (2.9, 2.1), 4.86, 5.26, key, ink,
                   pressable=('2', '4', '5', '6', '8'))
    glow = parts.light(body, 'glow', (-6, 23.5, 0), (6, 35.5, 4.86), '#BFE0FF', inset=0.1)
    snake = parts.pixels(body, 'snake', ['####'], {'#': '#103010'}, -3, 30, 4.86)

    c = m.clip('focused', 4.6)
    # it rings: two bursts of buzzing, each rattling it a step across the table, the screen lit with each
    for k, t in enumerate((0.0, 0.55)):
        _buzz(c, body, t, 0.4)
        c.path(body, t, 0.42, [((1.4 if k == 0 else -1.4), 0.5, 0)])
        c.show(glow, [(t, t + 0.4)], glow.out)
    c.press(call, answered, depth=0.3, axis=(0, 0, -1))
    for t, n in ((1.4, '6'), (1.65, '6'), (1.9, '2'), (2.15, '4'), (2.4, '4'), (2.65, '8'), (2.9, '5')):
        c.press(keys[n], t, depth=0.3, axis=(0, 0, -1), dur=0.15)
    c.press(navi, home, depth=0.3, axis=(0, 0, -1))
    c.path(snake, 1.4, 1.6, [(2, 0, 0), (4, 0, 0), (4, 2, 0), (2, 2, 0), (0, 2, 0)])
    c.hop(body, 3.4, dur=0.6, height=3, squash=0.15, lean=(0, 0, 8))
    return m


@card('symbian')
def symbian(mid):
    m = Model(mid, 'Symbian', UPRIGHT, note='an unbranded two-way slider phone of the late 2000s standing up, silver '
              'and plum, its screen and navi ring; its focused clip slides it open to show the keypad and presses '
              'keys, snaps it shut, then slides the other way to show the media keys as a note pops out')
    silver, plum, key, ink = '#C9C7C2', '#4A373A', '#C2BDB4', '#1E1E22'
    phone = m.part('phone', (0, 0, 0))
    media = [R(2, 1, 20, 6, '#2E2E2E')] + [R(4 + 5 * k, 3, 2, 2, '#F0F0F0') for k in range(4)]
    _rounded(phone, 'back', -12, 12, 0, 46, -5, 0, plum, top=_rows([2, 1], [2, 1]), bottom=_rows([2, 1], [2, 1]),
             face=media, right=[H(0, 2, 5, 'base-1')], back=[C(14, 8, 3, '#A8A49A'), C(14, 8, 2, '#202020')])
    keys = _keypad(phone, [-6.3, 0, 6.3], [11.9, 9.1, 6.4, 3.6], (5.8, 2.4), 0, 0.3, key, ink,
                   pressable=('2', '5', '8'))
    face = phone.part('face', (0, 0, 2.7))
    dialled = ((0.75, '2'), (0.95, '5'), (1.15, '8'), (1.35, '5'))   # the keys pressed (below)
    shut, player, done = 1.6, 2.3, 3.6   # the keypad slid away, the media keys out, and away again

    def screen(x, y, w, h, t=0.0, length=0.0):
        """The phone's home screen: the time and three apps at rest; while it plays, the dialler filling with the
        keys pressed while the keypad is out, then a music player as the media keys come out and a note pops out."""
        if length and dialled[0][0] <= t < shut:
            number = ''.join(n for at, n in dialled if t >= at)
            return [R(x, y, w, h, '#101418'), T(x + (w - font.measure(number)) // 2, y + 8, number, '#FFFFFF'),
                    R(x + 2, y + h - 5, w - 4, 3, '#1A9A6A')]
        if length and player <= t < done:
            played = round((w - 4) * (t - player) / (done - player))
            return [R(x, y, w, h, '#2A1A3A'), S(x + 7, y + 6, SPRITES['note'], {'#': '#F0D040'}),
                    H(x + 2, y + 16, w - 4, '#5A4A6A'), H(x + 2, y + 16, played, '#F0D040')]
        return [GRAD(x, y, w, h, '#1A7A9A', '#60C0A0', 5), T(x + 5, y + 3, '12', '#FFFFFF'),
                H(x + 4, y + 9, 10, '#E0F0F0'), R(x + 1, y + 20, 3, 3, '#F0F0F0'), R(x + 7, y + 20, 3, 3, '#F0D040'),
                R(x + 13, y + 20, 3, 3, '#F06040')]
    screen.moves = True

    look = [RR(1, 1, 22, 44, silver, r=2), R(10, 2, 4, 1, '#3A3A3A'), C(18.5, 2.5, 1, '#202020'),
            R(2, 5, 20, 27, '#0C0B0A'), PICTURE(3, 6, 18, 25, screen)] + [
        C(12, 39.5, 4, '#A8A49A'), C(12, 39.5, 2.2, silver), R(2, 34, 4, 1, '#8A8680'), R(18, 34, 4, 1, '#8A8680'),
        R(2, 37, 3, 2, '#1A9A6A'), R(19, 37, 3, 2, '#C0392B'), R(2, 41, 3, 1, '#8A8680'), R(19, 41, 3, 1, '#8A8680')]
    _rounded(face, 'face', -12, 12, 0, 46, 0.4, 5, plum, top=_rows([2, 1], [2, 1]), bottom=_rows([2, 1], [2, 1]),
             face=look, right=[H(0, 2, 5, 'base-1')])
    note = parts.item(phone, 'note', 'note', {'#': '#F0F0F0'}, 0.5, 40, -2.5)

    c = m.clip('focused', 4.8)
    c.tween(face, 'position', 0.1, 0.35, (0, 13.5, 0), ease='out_back')
    c.squash(phone, 0.45, 0.06, 0.25)
    for t, n in dialled:
        c.press(keys[n], t, depth=0.25, axis=(0, 0, -1), dur=0.15)
    c.tween(face, 'position', shut, 0.3, (0, -13.5, 0), ease='in')
    c.squash(phone, 1.9, 0.08, 0.3)
    # the other way: the back half rises behind the face (which stays on the table), showing the media keys
    c.tween(phone, 'position', 2.2, 0.35, (0, 5.6, 0), ease='out_back')
    c.tween(face, 'position', 2.2, 0.35, (0, -5.6, 0), ease='out_back')
    c.pop_out(note, 2.6, 0.9, (0, 9, 4.6))
    c.tween(phone, 'position', 3.6, 0.3, (0, -5.6, 0))
    c.tween(face, 'position', 3.6, 0.3, (0, 5.6, 0))
    c.squash(phone, 3.9, 0.08, 0.3)
    c.hop(phone, 4.15, dur=0.55, height=2.5, squash=0.14)
    return m


@card('android')
def android(mid):
    m = Model(mid, 'Android', UPRIGHT, note='an unbranded modern smartphone leaning on a desk stand, its lock screen '
              'showing the time; its focused clip buzzes it with a notification, turns it landscape for a kart '
              'racer, tilting it to steer as the kart weaves, and turns it back upright')
    frame, glass, stand_c = '#3A3C40', '#050412', '#5A5C60'
    stand = m.part('stand', (0, 0, 0))
    stand.box((-13.5, 0, -8), (13.5, 1.5, 10), stand_c, name='stand_base', top=[H(1, 1, 25, 'base+0.6')])
    stand.box((-12, 1.5, 6.6), (12, 3.5, 8.1), stand_c, name='stand_lip')
    lean = stand.part('lean', (0, 1.5, 6.6), rot=(-16, 0, 0))
    lean.box((-10.5, 1.5, 2.6), (10.5, 30, 4.1), stand_c, name='stand_rest')
    phone = lean.part('phone', (0, 25.5, 5.35))
    look = [R(1, 1, 21, 46, glass), GRAD(1, 1, 21, 46, '#2A3A8A', '#C04878', steps=6), T('c', 8, '12:30', '#FFFFFF'),
            H(6, 15, 11, '#E0E0F0'), C(5, 42, 1.5, '#FFFFFF'), C(17, 42, 1.5, '#FFFFFF'), H(8, 45, 7, '#FFFFFF'),
            P(11, 3, '#000000')]
    _rounded(phone, 'phone', -11.5, 11.5, 1.5, 49.5, 4.1, 6.6, frame, top=_rows([2, 1], [2, 1]),
             bottom=_rows([2, 1], [2, 1]), face=look, right=[V(1, 12, 6, 'base-1')])
    phone.box((11.5, 32.5, 4.8), (11.7, 38.7, 5.9), '#4A4C50', rim=False, name='volume')
    phone.box((11.5, 27.3, 4.8), (11.7, 30.3, 5.9), '#4A4C50', rim=False, name='power')
    # the game in landscape, waiting under the glass deep enough that its kart stays hidden too
    lgame = phone.part('lgame', (0, 25.5, 5.8))
    lgame.box((-10.5, 2.5, 5.6), (10.5, 48.5, 6.0), '#101010', rim=False, name='lgame_glass',
              flat=('back', 'left', 'right', 'top', 'bottom'), front=[TURNED(0, 0, 21, 46, 'sky')])
    kart = parts.pixels(lgame, 'kart', _turned_rows(['..##.', '.####', '#####', '.#..#']), {'#': '#E03030'},
                        -5.5, 42.5, 6.0, depth=0.25)

    def turn(t, up):
        k = 1 if up else -1
        c.tween(phone, 'rotation', t, 0.5, (0, 0, 90 * k), ease='out')
        # on its side, held a little above the stand: tilted to steer, its lower end would dip into the base
        c.tween(phone, 'position', t, 0.5, (0, -10 * k, 0), ease='out')
        c.curve(phone, 'position', t, 0.5, lambda u: (0, 7 * math.sin(math.pi * (1 - (1 - u) ** 3)), 0))

    c = m.clip('focused', 4.8)
    _buzz(c, phone, 0.0, 0.5, amp=0.4)
    turn(0.65, True)
    c.squash(stand, 1.15, 0.05, 0.3)
    c.show(lgame, [(1.2, 3.4)], (0, 0, 0.62))
    c.curve(phone, 'rotation', 1.4, 1.8, lambda u: (0, 0, 8 * math.sin(2 * math.pi * 2 * u) * math.sin(math.pi * u)))
    c.path(kart, 1.4, 1.8, [(0, -6, 0), (1.5, -12, 0), (-1, -18, 0), (0, -10, 0)])
    turn(3.45, False)
    c.squash(stand, 3.95, 0.05, 0.3)
    _buzz(c, phone, 4.2, 0.3, amp=0.25)
    return m
