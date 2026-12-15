"""16- and 32-bit home computers: the Amiga, the Atari ST, the Archimedes, the Macintosh and the Apple IIGS, and
Japan's PC-98, X68000 and FM Towns. The helpers at the top (a monitor with any picture, pictures that come up over its
glass, figures and a pointer on it, a mouse, rows of keys, a 5.25-inch floppy) are pcs.py's too."""
import math
import random

from craft import DESK, C, DIAG, F, H, KEYS, LED, P, PICTURE, R, SLOT, STRIPES, T, V, VENTS, Model, parts, video
from craft.colour import shade
from craft.motion import out_back
from systems import card

ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')
ARROW = ['#....', '##...', '#o#..', '#oo#.', '#ooo#', '#o##.', '##...']
MINI_ARROW = ['o..', 'oo.', 'ooo', 'o..']


# -- shared pieces ---------------------------------------------------------------------------------------------------
def monitor(parent, name, cx, y, cz, w, h, d, colour, screen, inset=2, chin=0, bezel=None, front_d=None, extra=(),
            glass=None):
    """A monitor standing on y facing +z, as parts.crt, but its picture any paint ops (screen(x, y, w, h) returns
    them) and extra= ops for the rest of its front; glass=(x, y, w, h) places the picture on the front's canvas
    instead of inset and chin (a television's, its controls beside it). Returns its part, with .screen =
    (x0, y0, x1, y1, z) of the glass."""
    part = parent.part(name, (cx, y, cz))
    fd = front_d or max(2, round(d * 0.4))
    gx, gy, sw, sh = glass or (inset, inset, w - 2 * inset, h - 2 * inset - chin)
    ops = [R(gx - 1, gy - 1, sw + 2, sh + 2, bezel)] if bezel else []
    ops += [PICTURE(gx, gy, sw, sh, screen)] + list(extra)
    part.box((cx - w / 2, y, cz - fd), (cx + w / 2, y + h, cz), colour, name=f'{name}_front', front=ops)
    if d > fd:
        bw, bh = w * 0.75, h * 0.75
        part.box((cx - bw / 2, y + (h - bh) / 2, cz - d), (cx + bw / 2, y + (h + bh) / 2, cz - fd),
                 shade(colour, -0.4), name=f'{name}_back',
                 back=[VENTS(2, 2, max(1, round(bw) - 4), max(1, round(bh) - 4), 'base-1.2', period=2)])
    x0, y1 = cx - w / 2 + gx, y + h - gy
    part.screen = (x0, y1 - sh, x0 + sw, y1, cz)
    return part


def glass_size(mon):
    """A monitor's glass in pixels across and down, for a picture() covering it."""
    x0, y0, x1, y1, z = mon.screen
    return round(x1 - x0), round(y1 - y0)


def picture(parent, name, glass, ops, rect=None, colour='#000000', lift=0.0, pivot=None):
    """A picture drawn into the screen's video (parent's screen, glass its .screen) while a clip brings it out
    (c.show(p, spans, p.out), or zoom()): rect = (x0, y0, x1, y1) in the model's units (the whole glass by default);
    ops paint it from its own top left. lift draws it over another picture shown at the same time; pivot (x, y) is
    where it grows from, if a clip scales it (zoom())."""
    gx0, gy0, gx1, gy1, z = glass
    x0, y0, x1, y1 = rect or (gx0, gy0, gx1, gy1)
    px, py = pivot or ((x0 + x1) / 2, (y0 + y1) / 2)
    p = parent.part(name, (px, py, z))
    p.virtual, p.out = True, (0, 0, 1)
    area = (round(x0 - gx0), round(gy1 - y1), round(x1 - x0), round(y1 - y0))
    parent.screen_layers.append(video.Window(p, ops, area, (px - gx0, gy1 - py), lift, colour))
    return p


def figure(parent, name, rows, pal, x0, ytop, glass):
    """A figure of a box a pixel over a screen (glass = its .screen), waiting behind the glass at rest; brought out by
    .out, it stands in front of any picture() (tween it out and back: it can move in between)."""
    f = parts.pixels(parent, name, rows, pal, x0, ytop, glass[4] - 0.36, depth=0.3)
    f.out = (0, 0, 0.62)
    return f


def pointer(parent, name, glass, x, y, fill='#FFFFFF', edge='#101014', rows=ARROW):
    """The mouse's pointer on a screen, its tip at (x, y) from the glass's top left, over any picture()."""
    x0, y0, x1, y1, z = glass
    return parts.pixels(parent, name, rows, {'#': edge, 'o': fill}, x0 + x, y1 - y, z + 0.3, depth=0.3)


def mouse(parent, name, cx, y, cz, colour, w=4, d=6, h=1.6, buttons=2, seam='base-1.5', keys=None, clicks=True):
    """A mouse on the desk, its buttons (keys= their colour, if not the body's) at its far end (-z) and its lead
    running back: a part (glide() moves it) holding, if it clicks, a part for its buttons (.button, which click()
    presses); a mouse that never clicks keeps its buttons in its own part."""
    part = parent.part(name, (cx, y, cz))
    n = round(w)
    seams = [H(0, 1, n, seam)] + [V(round(k * (n + 1) / buttons) - 1, 0, 2, seam) for k in range(1, buttons)]
    part.box((cx - w / 2, y, cz - d / 2 + 2), (cx + w / 2, y + h, cz + d / 2), colour, name=f'{name}_body')
    btn = part.part(f'{name}_buttons', (cx, y + h, cz - d / 2 + 1)) if clicks else part
    btn.box((cx - w / 2, y + 0.1, cz - d / 2), (cx + w / 2, y + h, cz - d / 2 + 2), keys or colour,
            name=f'{name}_keys', rim=False, top=seams, flat=('left', 'right', 'bottom', 'back', 'front'))
    part.box((cx - 0.3, y, cz - d / 2 - 3), (cx + 0.3, y + 0.5, cz - d / 2), '#34322E', rim=False, flat=ALL,
             name=f'{name}_lead')
    part.button = btn
    return part


def glide(c, ptr, mouse_part, moves, gain=1.6):
    """Moves a pointer through moves = [(t, dur, (dx, dy)), ...], offsets from its rest (the last back to (0, 0)), and
    its mouse (if any) with it, dx / gain across the desk and dy / gain away from the user."""
    px = py = 0.0
    for t, dur, (x, y) in moves:
        c.tween(ptr, 'position', t, dur, (x - px, y - py, 0))
        if mouse_part:
            c.tween(mouse_part, 'position', t, dur, ((x - px) / gain, 0, -(y - py) / gain))
        px, py = x, y
    if (px, py) != (0, 0):
        raise ValueError(f'{ptr.name}: its moves end away from rest')


def click(c, mouse_part, t, double=False):
    """The mouse's button clicked (twice, double), the mouse dipping under the finger: the button goes down no
    further than the floor it stands on can take."""
    for k in range(2 if double else 1):
        c.press(mouse_part.button, t + 0.16 * k, depth=0.3, dur=0.12)
        c.curve(mouse_part, 'scale', t + 0.16 * k, 0.12, lambda u: (0, -0.12 * math.sin(math.pi * u), 0))


def key_rows(parent, name, x0, x1, y, z_front, rows, key, gap, pitch=2.0, h=0.6, step=0.0):
    """Keys standing on a deck in rows (row 0 nearest the user, at z_front, the others behind it, each pitch deeper
    and step higher): each row a part, so a clip can type them in a wave. Returns the parts, front row first."""
    out = []
    for k in range(rows):
        z1 = z_front - k * pitch
        yy = y + k * step
        part = parent.part(f'{name}{k}', ((x0 + x1) / 2, yy, z1 - pitch / 2))
        n = round(x1 - x0)
        top = [R(0, 0, n, 1, key)] + [V(i, 0, 1, gap) for i in range(1 + k % 2, n, 2)]
        part.box((x0, yy, z1 - pitch + 0.25), (x1, yy + h, z1), key, rim=False, name=f'{name}{k}_keys',
                 top=top, front=[H(0, 0, n, 'base-1')],
                 flat=('back', 'left', 'right', 'bottom'))
        part.kind = 'button'   # a row of keys, pressed into its deck (check.py lets it go a little way)
        out.append(part)
    return out


def floppy525(parent, name, cx, y, cz, size=11, side=False):
    """A 5.25-inch floppy in its black sleeve (its label, hub and read window), going into a drive towards -z: lying
    flat, or standing on its edge facing +x (side=True)."""
    s, label = round(size), '#F0EEE6'
    ops = [R(1, s - 4, s // 2, 2, label), H(2, s - 4, s // 2 - 2, '#3050B0'), C(s / 2, s / 2, 1.7, '#5A5A62'),
           C(s / 2, s / 2, 0.9, '#0A0A0C'), R(s // 2 - 1, 1, 2, 3, '#5A5A62')]
    if side:
        part = parent.part(name, (cx, y + size / 2, cz))
        side_ops = [R(1, s - 4, s // 2, 2, label), C(s / 2, s / 2, 1.7, '#5A5A62'), C(s / 2, s / 2, 0.9, '#0A0A0C'),
                    R(s - 4, s // 2 - 1, 3, 2, '#5A5A62')]
        part.box((cx - 0.25, y, cz - size / 2), (cx + 0.25, y + size, cz + size / 2), '#18181C', rim=False,
                 name=f'{name}_sleeve', right=side_ops, left=side_ops, flat=('front', 'back', 'top', 'bottom'))
    else:
        part = parent.part(name, (cx, y + 0.25, cz))
        part.box((cx - size / 2, y, cz - size / 2), (cx + size / 2, y + 0.5, cz + size / 2), '#18181C', rim=False,
                 name=f'{name}_sleeve', top=ops, flat=('front', 'back', 'left', 'right', 'bottom'))
    return part


def zoom(c, pic, t_open, t_close, dur=0.25, small=0.12):
    """A picture() zooming open from its pivot at t_open and shut into it at t_close, a window from its icon. It
    moves out and in with tweens (smooth, as its scale is), and its scale jumps only while it's behind the glass."""
    k = 1 - small
    c.tween(pic, 'position', t_open, 0.02, pic.out)
    c.curve(pic, 'scale', t_open, dur, lambda u: (-k * (1 - out_back(u, 1.7)),) * 2 + (0,))
    c.curve(pic, 'scale', t_close, dur + 0.02, lambda u: (-k * min(1.0, u * (dur + 0.02) / dur) ** 2,) * 2 + (0,))
    c.tween(pic, 'position', t_close + dur - 0.02, 0.02, tuple(-v for v in pic.out))


def shoot(c, shot, t, dx, rise, dur=0.22):
    """A shot (a hidden figure) fired from dx across its rest place, flying up by rise and gone."""
    out = shot.out[2]
    c.tween(shot, 'position', t, 0.02, (dx, 0, out))
    c.tween(shot, 'position', t + 0.03, dur, (0, rise, 0), ease='in')
    c.tween(shot, 'position', t + 0.04 + dur, 0.02, (-dx, -rise, -out))


def wave(c, rows, t, gap=0.07, depth=0.4, dur=0.16, back=False):
    """Types every row in turn, a wave rolling across the keyboard (back=True: from the back row)."""
    order = list(reversed(rows)) if back else rows
    for k, r in enumerate(order):
        c.press(r, t + gap * k, depth=depth, dur=dur)
    return t + gap * len(order) + dur


# -- pictures ----------------------------------------------------------------------------------------------------------
def workbench(x, y, w, h):
    """An Amiga's desktop of 1987: blue, the screen's white title bar, a disk and a drawer, a window with icons."""
    blue, white, orange, ink = '#0055AA', '#FFFFFF', '#FF8A00', '#000022'
    ops = [R(x, y, w, h, blue), R(x, y, w, 2, white), H(x + 1, y, 6, blue), R(x + w - 5, y, 2, 2, blue),
           R(x + w - 3, y, 3, 2, ink), P(x + w - 2, y, white)]
    # the disk's icon and the RAM disk's drawer at the right
    ops += [R(x + w - 6, y + 4, 4, 4, white), R(x + w - 6, y + 4, 4, 1, orange), R(x + w - 5, y + 6, 2, 2, ink),
            R(x + w - 6, y + 10, 4, 3, orange), H(x + w - 6, y + 11, 4, ink)]
    # a window: white border, a title bar with its gadgets, two icons
    wx, wy, ww, wh = x + 2, y + 4, w - 11, h - 6
    ops += [F(wx, wy, ww, wh, white), R(wx, wy, ww, 2, white), P(wx + 1, wy, orange), R(wx + ww - 3, wy, 2, 2, orange),
            R(wx + 3, wy + 4, 3, 3, orange), H(wx + 3, wy + 5, 3, white), R(wx + 8, wy + 4, 4, 3, white),
            H(wx + 8, wy + 5, 4, orange), R(wx + 3, wy + 9, 3, 2, white)]
    return ops


def copper_title(x, y, w, h):
    """A made-up Amiga game's title: copper bars over a chequered floor running to the horizon."""
    bars = ['#200A40', '#5A1478', '#B02A8A', '#F05A6A', '#FFB050', '#FFF0A0', '#FFB050', '#F05A6A', '#B02A8A']
    ops = [R(x, y, w, h, '#05051A')]
    ops += [H(x, y + 1 + k, w, c) for k, c in enumerate(bars)]
    ops += [T(x + (w - 23) // 2, y + 3, 'SKYRUN', '#101028')]
    gy = y + h - 6
    ops += [R(x, gy, w, 6, '#1040A0')]
    for j in range(6):
        for i in range(0, w, 2):
            if (i // 2 + j) % 2:
                ops.append(R(x + i, gy + j, 2, 1, '#F0F0F0'))
    return ops


# -- the cards -------------------------------------------------------------------------------------------------------
@card('amiga')
def amiga(mid):
    m = Model(mid, 'Amiga', DESK, note='an Amiga 500 in front of its 1084S monitor, Workbench on its screen; its '
              'focused clip spits a floppy out of the drive in its side, flips it and takes it back, flickers the '
              'drive light, flies a ship over a made-up game and hops for joy before Workbench comes back')
    case, key, dark_key = '#D8D1BE', '#E6E1D2', '#A29D8E'
    desk = m.part('desk', (0, 0, 0))
    mon = monitor(desk, 'monitor', -3, 0, -12, 32, 28, 18, '#CFC8B5', workbench, inset=2, chin=5, bezel='#3A3834',
                  extra=[R(2, 23, 28, 4, 'base-0.6'), LED(26, 24, '#40D050', 2, 1)])
    comp = desk.part('computer', (0, 0, 4))
    # the raised back: the badge, the lights and the grooves on top, the drive's slot in its right end
    comp.box((-25, 0, -10), (25, 6, 3), case, name='back',
             top=[VENTS(1, 1, 48, 5, 'base-0.9', period=2), T(22, 7, 'AMIGA', '#8A8272'),
                  LED(43, 10, '#E04030', 2, 1), LED(46, 10, '#3A5A40', 2, 1)],
             right=[SLOT(1, 2, 8, 1), R(10, 2, 2, 1, '#8A8474'), H(1, 4, 11, 'base-0.6')],
             front=[H(0, 1, 50, 'base-0.5')])
    # the keyboard's deck: the wide function keys, the main block, the cursor keys and the keypad
    keys = [R(2, 1, 1, 1, dark_key)] + [R(5 + 3 * k + (k >= 5), 1, 2, 1, dark_key) for k in range(10)]
    keys += [KEYS(2, 3, 32, 9, key, '#8A8474'), R(1, 3, 1, 9, '#8A8474'),
             P(37, 9, dark_key), R(36, 11, 3, 1, dark_key), KEYS(41, 3, 8, 9, key, '#8A8474', stagger=False)]
    comp.box((-25, 0, 3), (25, 3.5, 17), case, name='deck', top=keys, front=[H(0, 1, 50, 'base-0.4')])
    space = parts.button(comp, 'space', (-12, 3.5, 14), (-2, 3.9, 15), key)
    disk = parts.floppy(comp, 'disk', 20.2, 3.2, -2, size=8, colour='#24439C', label='#E8E4D8', shutter='#B8BCC4',
                        pivot=(20.2, 3.5, -2))
    busy = parts.light(comp, 'busy', (21, 6, 0), (23, 6, 1), '#50FF60', face='top')
    x0, y0, x1, y1, z = mon.screen
    game = picture(mon, 'game', mon.screen, copper_title(0, 0, round(x1 - x0), round(y1 - y0)))
    ship = figure(mon, 'ship', 'ship', {'#': '#F8F8F8'}, x0 + 2, y0 + 7, mon.screen)
    ptr = pointer(mon, 'pointer', mon.screen, 9, 8, fill='#E84020', edge='#200A08')

    c = m.clip('focused', 5.0)
    c.squash(comp, 0.05, 0.07, 0.3)
    c.slide(disk, 0.2, 1.65, (10.5, 0, 0), hold=1.05, ease_out='out_back')
    c.pop(disk, 0.55, 0.95, (-7, 13, 1), spin=(0, 0, 360))
    c.squash(comp, 1.85, 0.1, 0.4)
    c.show(busy, [(1.9, 2.1), (2.2, 2.45), (2.55, 2.7), (2.8, 3.2), (3.35, 3.5)], busy.out)
    c.show(game, [(2.15, 4.4)], game.out)
    c.tween(ship, 'position', 2.2, 0.03, ship.out)
    c.path(ship, 2.3, 1.9, [(5, 3, 0), (10, -2, 0), (15, 2, 0), (19, -1, 0), (10, 1, 0)])
    c.tween(ship, 'position', 4.35, 0.03, tuple(-v for v in ship.out))
    c.presses(space, (2.6, 2.95, 3.3, 3.65), depth=0.35, dur=0.14)
    c.hop(comp, 3.9, dur=0.55, height=2.5, squash=0.12)
    c.wiggle(mon, 4.0, 0.7, amp=(0, 0, 3), cycles=2)
    c.hide(ptr, [(2.15, 4.4)])
    return m


def gem(x, y, w, h):
    """An Atari ST's desktop: green, the white menu bar, two floppy drives' drawers and the trash."""
    green, white, ink = '#1FA531', '#FFFFFF', '#101010'
    ops = [R(x, y, w, h, green), R(x, y, w, 2, white)]
    ops += [H(x + 1 + 5 * k, y, 3, ink) for k in range(4)]
    for k in range(2):
        ops += [R(x + 1, y + 3 + 5 * k, 4, 3, white), F(x + 1, y + 3 + 5 * k, 4, 3, ink), H(x + 2, y + 4 + 5 * k, 2, ink)]
    ops += [R(x + 2, y + h - 4, 3, 4, white), H(x + 1, y + h - 4, 5, ink), V(x + 3, y + h - 3, 2, ink)]
    return ops


def gem_window(w, h):
    """The floppy's window open over the desktop: its striped title bar, its gadgets and three programs' icons."""
    white, ink = '#FFFFFF', '#101010'
    ops = [R(0, 0, w, h, white), F(0, 0, w, h, ink), H(0, 2, w, ink), R(1, 1, w - 2, 1, '#C8C8C8'),
           P(1, 1, ink), P(w - 2, 1, ink), V(w - 3, 3, h - 4, ink)]
    for k, (ix, iy) in enumerate(((2, 4), (8, 4), (2, 9))):
        ops += [F(ix, iy, 4, 4, ink), R(ix + 1, iy + 1, 2, 2, '#1FA531' if k == 2 else '#C8C8C8')]
    return ops


def platform_title(w, h):
    """A made-up platform game's title: a sky, a sun, floating ledges and the title on its banner."""
    ops = [R(0, 0, w, h, '#5AB4FF'), R(0, h - 4, w, 4, '#3A9A3A'), H(0, h - 4, w, '#8AE060'),
           R(0, h - 2, w, 2, '#7A4A20'), C(w - 2.5, 3.5, 1.6, '#FFE040'),
           R(3, h - 9, 7, 1, '#7A4A20'), H(3, h - 10, 7, '#8AE060'), R(w - 11, h - 8, 7, 1, '#7A4A20'),
           H(w - 11, h - 9, 7, '#8AE060'), R(1, 1, 21, 7, '#E83A30'), F(1, 1, 21, 7, '#F8E8C0'),
           T(2, 2, 'HOPPA', '#FFFFFF')]
    return ops


@card('atarist')
def atari_st(mid):
    m = Model(mid, 'Atari ST', DESK, note='a 520STFM in front of its SC1224, GEM\'s green desktop on it, its mouse '
              'at its side; its focused clip pushes a floppy into the drive, glides the mouse to open the floppy\'s '
              'window and run a game, flickers the drive light and clicks a figure into hops before the desktop '
              'comes back')
    case, key, light = '#B4AE9C', '#E0DCCE', '#CFC9B6'
    desk = m.part('desk', (0, 0, 0))
    mon = monitor(desk, 'monitor', -2, 0, -13, 32, 27, 17, '#BABEB5', gem, inset=3, chin=4, bezel='#6E726A',
                  extra=[T(3, 21, 'ATARI', '#2A3A7A'), LED(28, 22, '#40D050')])
    comp = desk.part('computer', (0, 0, 3))
    comp.box((-25, 0, -12), (25, 5.6, -3), case, name='back',
             top=[DIAG(1 + 3 * k, 7, 7, 'base-0.8') for k in range(16)] + [H(0, 8, 50, 'base-1')],
             right=[SLOT(1, 2, 7, 1), R(2, 4, 2, 1, 'base-1')], front=[H(0, 1, 50, 'base-0.6')])
    # the band of slanted function keys, ATARI at its right
    fkeys = []
    for k in range(10):
        fkeys += [H(2 + 3 * k, 1, 2, light), H(1 + 3 * k, 2, 2, light), H(1 + 3 * k, 3, 2, 'base-0.8')]
    comp.box((-25, 0, -3), (25, 4.4, 2), case, name='band', top=fkeys + [T(31, 0, 'ATARI', '#2A3A7A')],
             front=[H(0, 1, 50, 'base-0.5')])
    keys = [KEYS(2, 1, 32, 9, key, '#8E8878'), R(1, 1, 1, 9, '#8E8878'), R(36, 1, 5, 4, light), P(38, 7, key),
            R(37, 9, 3, 1, key), KEYS(42, 1, 7, 9, key, '#8E8878', stagger=False), LED(2, 12, '#40D050')]
    comp.box((-25, 0, 2), (25, 3.2, 16), case, name='deck', top=keys, front=[H(0, 1, 50, 'base-0.4')])
    disk = parts.floppy(comp, 'disk', 20.6, 2.8, -6.5, size=7, colour='#3C3E44', label='#E8E4D8',
                        pivot=(20.6, 3.1, -6.5))
    busy = parts.light(comp, 'busy', (25, 1.4, -10), (25, 2.2, -9), '#40FF50', face='right')
    rat = mouse(desk, 'mouse', 31, 0, 6, '#B8B3A3', w=5, d=7, h=1.8, buttons=2)
    x0, y0, x1, y1, z = mon.screen
    win = picture(mon, 'window', mon.screen, gem_window(round(x1 - x0) - 7, round(y1 - y0) - 4),
                  rect=(x0 + 6, y0 + 1, x1 - 1, y1 - 3))
    black = picture(mon, 'loading', mon.screen, [], colour='#050505')
    title = picture(mon, 'title', mon.screen, platform_title(round(x1 - x0), round(y1 - y0)))
    hero = figure(mon, 'hero', 'hero', {'#': '#F8E030'}, x0 + 5, y0 + 9, mon.screen)
    ptr = pointer(mon, 'pointer', mon.screen, 15, 7)

    c = m.clip('focused', 5.4)
    c.slide(disk, 0.1, 0.5, (5, 0, 0), hold=0.05, ease_out='out', ease_back='in_back')
    c.squash(comp, 0.6, 0.08, 0.35)
    c.hop(rat, 0.2, dur=0.4, height=1.5, squash=0.15)
    glide(c, ptr, rat, [(0.55, 0.4, (-12, 2)), (1.5, 0.35, (-4, 4)), (4.65, 0.45, (0, 0))], gain=4)
    click(c, rat, 1.0, double=True)
    c.show(win, [(1.3, 2.3)], win.out)
    click(c, rat, 1.95, double=True)
    c.show(black, [(2.3, 2.85)], black.out)
    c.show(busy, [(2.3, 2.42), (2.5, 2.62), (2.7, 2.85)], busy.out)
    c.show(title, [(2.85, 4.6)], title.out)
    c.hide(ptr, [(2.3, 4.6)])
    c.tween(hero, 'position', 2.9, 0.03, hero.out)
    for k, t in enumerate((3.15, 3.6, 4.05)):
        click(c, rat, t - 0.05)
        c.hop(hero, t, dur=0.42, height=5, squash=0.0)
    c.path(hero, 3.15, 1.35, [(4, 0, 0), (8, 0, 0), (12, 0, 0)])
    c.tween(hero, 'position', 4.55, 0.03, tuple(-v for v in hero.out))
    c.hop(comp, 4.75, dur=0.5, height=2, squash=0.12)
    c.wiggle(mon, 4.8, 0.55, amp=(0, 0, 3), cycles=2)
    return m


def riscos(x, y, w, h):
    """An Archimedes' desktop: grey, the icon bar along the bottom, the floppy drive at its left and a task at its
    right, a pinned note."""
    ops = [R(x, y, w, h, '#A9ADB8'), R(x, y + h - 4, w, 4, '#E4E4E4'), H(x, y + h - 4, w, '#6E727C'),
           R(x + 1, y + h - 3, 3, 2, '#20409A'), H(x + 2, y + h - 3, 1, '#D8D8D8'),
           R(x + w - 4, y + h - 3, 3, 2, '#2A8A3A'), P(x + w - 3, y + h - 3, '#F0C840'),
           R(x + w - 7, y + 2, 5, 4, '#FFF4B0'), H(x + w - 6, y + 3, 3, '#8A7A40'), H(x + w - 6, y + 4, 2, '#8A7A40')]
    return ops


def filer(x, y, w, h):
    """A RISC OS filer window: its cream title bar and its icons, the first a game's."""
    ink = '#202020'
    ops = [R(x, y, w, h, '#DCDCDC'), F(x, y, w, h, ink), R(x + 1, y + 1, w - 2, 2, '#F2E6A0'), H(x, y + 3, w, ink),
           R(x + 1, y + 1, 2, 2, '#9A9A9A'), R(x + w - 3, y + 1, 2, 2, '#9A9A9A'),
           R(x + 2, y + 5, 4, 3, '#E84030'), P(x + 3, y + 5, '#F8E040'), H(x + 2, y + 9, 4, ink),
           R(x + 8, y + 5, 4, 3, '#4070D0'), H(x + 8, y + 9, 4, ink), R(x + 14, y + 5, 3, 3, '#F0F0F0'),
           F(x + 14, y + 5, 3, 3, '#7A7A7A'), H(x + 14, y + 9, 3, ink)]
    return ops


def starfield(x, y, w, h, title='', bg='#04061A'):
    """Space: stars, a ringed planet and a made-up title at the top."""
    rnd = random.Random(w * 100 + h)
    ops = [R(x, y, w, h, bg)]
    ops += [P(x + rnd.randrange(w), y + rnd.randrange(h), '#FFFFFF' if k % 3 else '#6A7AB0') for k in range(w * h // 14)]
    ops += [C(x + w - 6, y + h - 6, 3, '#D07A3A'), H(x + w - 11, y + h - 6, 11, '#F0C890')]
    if title:
        ops += [T(x + 1, y + 1, title, '#FFD040')]
    return ops


def riscos_menu(x, y, w, h):
    """RISC OS's menu, as the middle button brings it up: its title and three entries, the last chosen."""
    ink = '#202020'
    return [R(x, y, w, h, '#F4F4F4'), F(x, y, w, h, ink), R(x + 1, y + 1, w - 2, 2, '#B8BCC8'), H(x, y + 3, w, ink),
            H(x + 2, y + 5, w - 5, ink), H(x + 2, y + 7, w - 7, ink), R(x + 1, y + 9, w - 2, 2, ink),
            H(x + 2, y + 9, w - 6, '#F4F4F4')]


@card('archimedes')
def archimedes(mid):
    m = Model(mid, 'Archimedes', DESK, note='a BBC A3000 with its red function keys, its three-button mouse at its '
              'side and an Acorn colour monitor behind it showing RISC OS\'s icon bar; its focused clip clicks the '
              'floppy on the icon bar, opens its filer and runs a game, ripples the red keys while a ship flies, '
              'brings up the menu with the middle button and quits')
    case, key, red = '#E3DDCB', '#DCD6C6', '#D9472B'
    desk = m.part('desk', (0, 0, 0))
    mon = monitor(desk, 'monitor', -2, 2, -14, 32, 26, 18, '#DCD6C4', riscos, inset=3, chin=3, bezel='#504C46',
                  extra=[T(3, 21, 'ACORN', '#7A7262'), LED(28, 22, '#40D050')])
    mon.box((-10, 0, -26), (6, 2, -15), '#CFC9B6', name='monitor_base')
    comp = desk.part('computer', (0, 0, 3))
    comp.box((-25, 0, -12), (25, 6.6, -1), case, name='back',
             top=[VENTS(2, 1, 17, 9, 'base-1', period=2, vertical=True), VENTS(31, 1, 17, 9, 'base-1', period=2,
                                                                                vertical=True),
                  R(20, 2, 10, 7, 'base-0.3')],
             front=[R(2, 1, 16, 4, '#C8A040'), T(3, 1, 'ACORN', '#2A4A2A', tiny=True)],
             right=[SLOT(1, 3, 8, 1), R(9, 3, 1, 1, '#8A8474')])
    keys = [P(2, 1, '#B4AE9E'), KEYS(2, 4, 32, 11, key, '#8E887A'), R(1, 4, 1, 11, '#8E887A'),
            R(36, 4, 3, 4, '#B4AE9E'), P(37, 12, key), R(36, 14, 3, 1, key),
            KEYS(41, 4, 8, 11, key, '#8E887A', stagger=False), R(41, 1, 7, 2, '#C8A040'), T(42, 1, 'BBC', '#202020',
                                                                                          tiny=True)]
    comp.box((-25, 0, -1), (25, 3.4, 18), case, name='deck', top=keys, front=[H(0, 1, 50, 'base-0.4')])
    fkeys = []
    for k in range(3):
        g = parts.button(comp, f'fkeys{k}', (-21 + 10 * k, 3.4, 0.3), (-13 + 10 * k, 4.0, 1.7), red,
                         top=[R(0, 0, 8, 2, 'base'), V(2, 0, 2, 'base-0.7'), V(4, 0, 2, 'base-0.7'),
                              V(6, 0, 2, 'base-0.7')])
        fkeys.append(g)
    rat = mouse(desk, 'mouse', 31, 0, 6, '#D2CCBA', w=7, d=8, h=1.8, buttons=3, seam='#D2CCBA', keys='#4A4A52')
    x0, y0, x1, y1, z = mon.screen
    gw, gh = glass_size(mon)
    fil = picture(mon, 'filer', mon.screen, filer(0, 0, 18, 11), rect=(x0 + 2, y1 - 13, x0 + 20, y1 - 2))
    game = picture(mon, 'game', mon.screen, starfield(0, 0, gw, gh, 'ZAP!'))
    menu = picture(mon, 'menu', mon.screen, riscos_menu(0, 0, 11, 11), rect=(x0 + 12, y1 - 14, x0 + 23, y1 - 3),
                   lift=0.1)
    ship = figure(mon, 'ship', 'ship', {'#': '#E8F0FF'}, x0 + 4, y0 + 7, mon.screen)
    ptr = pointer(mon, 'pointer', mon.screen, 14, 5, fill='#5A8AF0', edge='#101848')

    c = m.clip('focused', 5.4)
    c.hop(rat, 0.05, dur=0.35, height=1.2, squash=0.15)
    glide(c, ptr, rat, [(0.3, 0.4, (-12, -11)), (1.2, 0.3, (-9, -5)), (3.3, 0.25, (-3, -4)), (4.5, 0.4, (0, 0))],
          gain=6)
    click(c, rat, 0.8)
    c.show(fil, [(0.95, 2.0)], fil.out)
    click(c, rat, 1.6, double=True)
    c.show(game, [(1.95, 4.15)], game.out)
    c.tween(ship, 'position', 2.0, 0.03, ship.out)
    c.path(ship, 2.05, 1.3, [(4, 3, 0), (9, -1, 0), (14, 2, 0), (8, 4, 0)])
    c.tween(ship, 'position', 3.35, 0.03, tuple(-v for v in ship.out))
    for k, g in enumerate(fkeys):
        c.press(g, 2.2 + 0.12 * k, depth=0.45, dur=0.18)
        c.press(g, 2.75 + 0.12 * k, depth=0.45, dur=0.18)
    click(c, rat, 3.4)
    c.show(menu, [(3.5, 4.15)], menu.out)
    click(c, rat, 4.0)
    c.hop(comp, 4.35, dur=0.5, height=2, squash=0.12)
    c.wiggle(mon, 4.45, 0.6, amp=(0, 0, 3), cycles=2)
    return m


def mac_desktop(x, y, w, h):
    """The first Macintosh's desktop, one bit deep: the grey desk, the menu bar, a window with its pinstriped title
    bar, the disk's icon."""
    ink, paper = '#101010', '#F2F2EC'
    ops = [R(x, y, w, h, '#B2B2AE')]
    ops += [P(x + i, y + j, '#94948F') for j in range(4, h, 2) for i in range((j // 2) % 2, w, 2)]
    ops += [R(x, y, w, 2, paper), H(x, y + 2, w, ink), H(x + 2, y, 2, ink), H(x + 6, y, 3, ink)]
    ops += [R(x + w - 4, y + 4, 3, 3, paper), F(x + w - 4, y + 4, 3, 3, ink),
            R(x + w - 4, y + h - 4, 3, 3, paper), H(x + w - 4, y + h - 4, 3, ink)]
    wx, wy, ww, wh = x + 1, y + 4, w - 7, h - 5
    ops += [R(wx, wy, ww, wh, paper), F(wx, wy, ww, wh, ink), H(wx + 1, wy + 1, ww - 2, ink), H(wx, wy + 2, ww, ink),
            P(wx + 2, wy + 1, paper)]
    return ops


def mac_game(x, y, w, h):
    """A made-up game in its window, one bit deep: the pinstriped title bar, ledges and the ground."""
    ink, paper = '#101010', '#F2F2EC'
    return [R(x, y, w, h, paper), F(x, y, w, h, ink), H(x + 1, y + 1, w - 2, ink), H(x, y + 3, w, ink),
            P(x + 2, y + 1, paper), H(x + 1, y + h - 2, w - 2, ink), H(x + 3, y + h - 6, 4, ink),
            H(x + w - 7, y + h - 8, 4, ink), P(x + w - 4, y + 5, ink), P(x + 5, y + 6, ink)]


@card('macintosh')
def macintosh(mid):
    m = Model(mid, 'Macintosh', DESK, note='the first Macintosh, its keyboard and mouse in front of it, its '
              'one-bit desktop on the screen; its focused clip somersaults a floppy out of the slot and back in, '
              'opens a game in a window with the mouse, clicks its figure into hops and hops for joy')
    case = '#D8D0BC'
    desk = m.part('desk', (0, 0, 0))
    mac = desk.part('mac', (0, 0, -4))
    face = [R(2, 2, 20, 16, 'base-1.4'), R(3, 3, 18, 14, '#101010'), PICTURE(4, 4, 16, 12, mac_desktop),
            SLOT(12, 22, 7, 1), R(17, 23, 2, 1, 'base-0.8'),
            STRIPES(3, 25, 2, ['#5EBD3E', '#FFB900', '#F78200', '#E23838', '#973999', '#009CDF'])]
    mac.box((-12, 2, -20), (12, 34, 8), case, name='case', front=face,
            top=[R(5, 2, 14, 2, 'base-1.6'), H(5, 4, 14, 'base-0.6')],
            right=[VENTS(4, 26, 20, 4, 'base-1', period=2, vertical=True)],
            left=[VENTS(4, 26, 20, 4, 'base-1', period=2, vertical=True)])
    mac.box((-11, 0, -19), (11, 2, 6), case, name='foot')
    glass = (-8, 18, 8, 30, 8.0)
    disk = parts.floppy(mac, 'disk', 3.5, 11.2, 4.2, size=7, colour='#2A2C34', pivot=(3.5, 11.5, 4.2))
    kb = parts.keyboard(desk, 'keyboard', -3, 0, 18, 30, 11, case, keys='#ECE6D6', gap='#8E8676', h=2, back_h=2.6)
    rat = mouse(desk, 'mouse', 18, 0, 17, case, w=5, d=8, h=1.8, buttons=1, seam='base-1.2')
    win = picture(mac, 'game', glass, mac_game(0, 0, 14, 9), rect=(glass[0] + 1, glass[1] + 1, glass[0] + 15,
                                                                   glass[1] + 10))
    hero = figure(mac, 'hero', ['.#.', '###', '.#.', '#.#'], {'#': '#101010'}, glass[0] + 4, glass[1] + 7, glass)
    ptr = pointer(mac, 'pointer', glass, 9, 5, fill='#101010', rows=MINI_ARROW)

    c = m.clip('focused', 5.2)
    c.squash(mac, 0.0, 0.06, 0.3)
    c.slide(disk, 0.15, 1.55, (0, 0, 8.5), hold=1.0, ease_out='out_back')
    c.pop(disk, 0.45, 0.95, (0, 9, 2), spin=(-360, 0, 0))
    c.squash(mac, 1.72, 0.08, 0.4)
    glide(c, ptr, rat, [(1.85, 0.35, (4, -1)), (2.45, 0.3, (-3, 1)), (4.55, 0.4, (0, 0))], gain=1.2)
    click(c, rat, 2.25, double=True)
    c.show(win, [(2.55, 4.5)], win.out)
    c.tween(hero, 'position', 2.6, 0.03, hero.out)
    for t in (2.9, 3.35, 3.8):
        click(c, rat, t - 0.05)
        c.hop(hero, t, dur=0.4, height=3, squash=0.0)
    c.path(hero, 2.9, 1.3, [(2, 0, 0), (5, 0, 0), (7, 0, 0)])
    c.tween(hero, 'position', 4.45, 0.03, tuple(-v for v in hero.out))
    c.hop(mac, 4.2, dur=0.6, height=3, squash=0.14)
    c.wiggle(mac, 4.75, 0.45, amp=(0, 0, 4), cycles=1.5)
    c.hop(kb, 4.3, dur=0.45, height=1.2, squash=0.1)
    return m


def gs_desktop(x, y, w, h):
    """An Apple IIGS desktop: the menu bar with its rainbow, the disks' icons and the trash on a violet desk."""
    ink, paper = '#101018', '#FFFFFF'
    ops = [R(x, y, w, h, '#5A50C0'), R(x, y, w, 2, paper), H(x, y + 2, w, ink),
           STRIPES(x + 1, y, 2, ['#5EBD3E', '#E23838'], 1), H(x + 5, y, 3, ink), H(x + 10, y, 3, ink)]
    ops += [R(x + w - 5, y + 4, 4, 4, '#E8E8E8'), R(x + w - 4, y + 4, 2, 1, '#606070'), H(x + w - 5, y + 9, 4, paper),
            R(x + w - 5, y + 11, 4, 3, '#B8B8C8'), H(x + w - 5, y + 11, 4, '#E8E8E8'),
            R(x + w - 5, y + h - 4, 3, 4, '#D8D8E0'), H(x + w - 6, y + h - 4, 5, '#E8E8E8')]
    return ops


def gs_title(x, y, w, h):
    """A made-up IIGS game's title: a sunset in many colours over the sea, the title in the sky."""
    bands = ['#2A1060', '#4A1A80', '#7A2A90', '#B03A8A', '#E0507A', '#F87A5A', '#FFA848', '#FFD050']
    ops = [R(x, y + k * 2, w, 2, c) for k, c in enumerate(bands)]
    ops += [C(x + w / 2, y + 15, 3, '#FFF0A0'), R(x, y + 15, w, h - 15, '#1A3A8A'),
            H(x + 3, y + 16, 6, '#6A8AE0'), H(x + w - 9, y + 17, 5, '#6A8AE0'), T(x + 2, y + 1, 'FLOAT', '#FFFFFF')]
    return ops


def gs_boot(x, y, w, h):
    """The machine coming up: bands of the rainbow on black."""
    cols = ['#5EBD3E', '#FFB900', '#F78200', '#E23838', '#973999', '#009CDF']
    return [R(x, y, w, h, '#000000')] + [R(x + 3, y + 3 + 2 * k, w - 6, 2, c) for k, c in enumerate(cols)]


BALLOON = ['.rrr.', 'ryryr', 'ryryr', '.rrr.', '..b..', '.bbb.']


@card('apple2gs')
def apple2gs(mid):
    m = Model(mid, 'Apple IIGS', DESK, note='the platinum IIGS with its AppleColor RGB monitor on it, its 3.5 drive '
              'beside it and its keyboard and mouse in front; its focused clip twirls a disk out of the drive and back '
              'in, boots in bands of colour to a made-up game whose balloon drifts as the keys ripple, and hops '
              'before the desktop comes back')
    case, key = '#E2DED3', '#F0EDE4'
    desk = m.part('desk', (0, 0, 0))
    gs = desk.part('iigs', (6, 0, -6))
    gs.box((-9, 0, -21), (21, 2.4, 8), case, name='plinth',
           front=[H(1, 0, 28, 'base-0.6'), LED(26, 1, '#40E050', 1, 1)])
    gs.box((-8.5, 2.4, -21), (20.5, 11, 6), case, name='lid',
           front=[STRIPES(2, 2, 2, ['#5EBD3E', '#FFB900', '#F78200', '#E23838', '#973999', '#009CDF']),
                  T(5, 2, 'IIGS', '#7A7870')],
           top=[VENTS(1, 2, 27, 23, 'base-0.7', period=3, vertical=True)])
    mon = monitor(gs, 'monitor', 6, 11, 5, 28, 25, 24, '#DEDAD0', gs_desktop, inset=3, chin=3, bezel='#3A3A3E',
                  extra=[STRIPES(3, 22, 2, ['#5EBD3E', '#FFB900', '#E23838', '#009CDF'], 1), LED(24, 22, '#40E050')])
    drive = desk.part('drive', (-16, 0, -2))
    drive.box((-22, 0, -12), (-10, 5.6, 8), case, name='drive_case',
              front=[SLOT(2, 1, 8, 1), LED(1, 1, '#2A3A2A'), R(10, 1, 1, 1, 'base-1'), H(3, 3, 6, 'base-0.6')],
              top=[VENTS(1, 2, 10, 15, 'base-0.7', period=3, vertical=True)])
    disk = parts.floppy(drive, 'disk', -16, 3.6, 3.5, size=7, colour='#4A5060', pivot=(-16, 3.9, 3.5))
    busy = parts.light(drive, 'busy', (-21, 4, 8), (-20, 5, 8), '#40FF50')
    rows = key_rows(desk, 'keys', -15, 13, 2, 22, 4, key, '#9A968C', pitch=2.0, h=0.5, step=0.35)
    desk.box((-16, 0, 13), (19, 2, 24), case, name='keyboard',
             top=[R(31 - 2, 2, 5, 8, '#9A968C'), KEYS(30, 2, 4, 8, key, '#9A968C', stagger=False)],
             front=[H(0, 0, 35, 'base-0.6')])
    rat = mouse(desk, 'mouse', 23.5, 0, 18, case, w=4.5, d=7, h=1.6, buttons=1, seam='base-1.2', clicks=False)
    x0, y0, x1, y1, z = mon.screen
    gw, gh = glass_size(mon)
    boot = picture(mon, 'boot', mon.screen, gs_boot(0, 0, gw, gh))
    title = picture(mon, 'title', mon.screen, gs_title(0, 0, gw, gh))
    balloon = figure(mon, 'balloon', BALLOON, {'r': '#E83A3A', 'y': '#FFD040', 'b': '#7A4A20'}, x0 + 4, y0 + 13,
                     mon.screen)

    c = m.clip('focused', 5.4)
    c.squash(drive, 0.05, 0.08, 0.3)
    c.slide(disk, 0.15, 1.6, (0, 0, 8), hold=1.0, ease_out='out_back')
    c.pop(disk, 0.45, 1.0, (2, 9, 2), spin=(0, 720, 0))
    c.squash(drive, 1.78, 0.1, 0.4)
    c.show(busy, [(1.8, 2.0), (2.1, 2.3), (2.4, 2.8)], busy.out)
    c.show(boot, [(1.9, 2.45)], boot.out)
    c.show(title, [(2.45, 4.55)], title.out)
    c.tween(balloon, 'position', 2.5, 0.03, balloon.out)
    c.path(balloon, 2.55, 1.9, [(3, 1.5, 0), (7, -0.5, 0), (11, 1.5, 0), (15, 0, 0), (8, 1, 0)])
    c.tween(balloon, 'position', 4.5, 0.03, tuple(-v for v in balloon.out))
    wave(c, rows, 2.7, gap=0.08)
    wave(c, rows, 3.3, gap=0.08, back=True)
    # they land together: squashed any wider, the IIGS and its drive would spread into each other
    c.hop(gs, 3.95, dur=0.55, height=2.5, squash=0.09)
    c.hop(drive, 4.05, dur=0.45, height=1.5, squash=0.08)
    c.hop(rat, 4.15, dur=0.4, height=1.2, squash=0.12)
    return m


def pc98_novel(x, y, w, h):
    """A made-up adventure game as the PC-98's were drawn: a town at night in dithered blues, the moon, lit windows,
    and the framed window its story is told in."""
    ops = [R(x, y, w, h - 6, '#0E1240'), R(x, y + 5, w, h - 11, '#24347E')]
    ops += [P(x + i, y + 4 + (i % 2), '#24347E') for i in range(w)]
    ops += [P(x + (k * 7 + 2) % w, y + (k * 3) % 4, '#C8D0FF') for k in range(5)]
    ops += [C(x + w - 5, y + 3, 1.7, '#F4ECB8'), R(x, y + h - 10, 5, 4, '#06081C'), R(x + 5, y + h - 12, 6, 6, '#06081C'),
            R(x + 11, y + h - 9, 5, 3, '#06081C'), R(x + 16, y + h - 11, 7, 5, '#06081C'),
            R(x + 23, y + h - 9, w - 23, 3, '#06081C'), P(x + 7, y + h - 10, '#F0C040'), P(x + 9, y + h - 8, '#F0C040'),
            P(x + 18, y + h - 9, '#F0C040'), P(x + 2, y + h - 8, '#F0C040')]
    ops += [R(x, y + h - 6, w, 6, '#000000'), F(x, y + h - 6, w, 6, '#D8D8E8'), P(x + 2, y + h - 4, '#FFFFFF')]
    return ops


def memory_check(x, y, w, h):
    """The PC-98 counting its memory as it starts."""
    return [R(x, y, w, h, '#000000'), T(x + 1, y + 1, 'MEMORY', '#E8E8E8'), T(x + 1, y + 7, '640KB', '#E8E8E8')]


@card('pc98')
def pc98(mid):
    m = Model(mid, 'PC-98', DESK, note='an NEC PC-9801VM with its colour monitor on it and its keyboard in front, a '
              'made-up adventure game on the screen; its focused clip turns drive 1\'s lever open, slides a '
              '5.25-inch floppy out and back in and turns the lever shut, presses POWER for the memory check, types '
              'the story\'s lines in with RETURN and bows')
    case, band, ink = '#DDD5BF', '#6E5444', '#5A4636'
    desk = m.part('desk', (0, 0, 0))
    unit = desk.part('unit', (0, 0, 12))
    front = [T(2, 2, 'PC-9801', ink), R(1, 8, 27, 2, band), VENTS(1, 10, 27, 2, 'base-1', period=1)]
    for r in (1, 7):
        front += [R(29, r, 16, 5, '#E9E2CE'), F(29, r, 16, 5, 'base-0.8'), H(31, r + 2, 9, '#1A1A1C'),
                  LED(30, r + 1, '#5A2420')]
    unit.box((-23, 0, -16), (23, 13, 12), case, name='case', front=front,
             top=[VENTS(4, 2, 38, 6, 'base-0.6', period=2)], right=[VENTS(3, 3, 20, 7, 'base-0.8', period=2)])
    unit.box((19, 2.2, 12), (20, 5.8, 12.6), '#3A3A3C', rim=False, name='lever2')
    lever = parts.button(unit, 'lever1', (19, 8.2, 12), (20, 11.8, 12.6), '#3A3A3C')
    power = parts.button(unit, 'power', (1, 1.2, 12), (4, 2.8, 12.6), '#C8BEA8', front=[H(0, 0, 3, '#B03A2A')])
    busy = parts.light(unit, 'busy', (7, 11, 12), (8, 12, 12), '#FF4A30')
    disk = floppy525(unit, 'disk', 13.5, 9.2, 6, size=11)
    mon = monitor(unit, 'monitor', -1, 13, 6, 34, 27, 22, case, pc98_novel, inset=3, chin=3, bezel='#1C1C1E',
                  extra=[T(3, 22, 'NEC', '#1E2A6A')])
    x0, y0, x1, y1, z = mon.screen
    gw, gh = glass_size(mon)
    mem = picture(mon, 'memory', mon.screen, memory_check(0, 0, gw, gh))
    lines = [picture(mon, f'line{k}', mon.screen, [R(0, 0, w, 1, '#F0F0F0')] + [P(i, 0, '#000000') for i in (3, 8, 12)],
                     rect=(x0 + 2, y0 + 3 - 2 * k, x0 + 2 + w, y0 + 4 - 2 * k)) for k, w in ((0, 19), (1, 14))]
    kb = parts.keyboard(desk, 'keyboard', 0, 0, 21, 46, 13, case, keys='#E2DDD0', gap='#8E918E', h=2, back_h=2.8,
                        top=[R(2, 2, 30, 1, '#8E918E'), KEYS(36, 4, 8, 7, '#8E918E', '#6A6D6A', stagger=False)])
    ret = parts.button(desk, 'return', (8.5, 2, 18), (10.5, 2.6, 21), '#E2DDD0', top=[R(0, 0, 2, 3, 'base')])

    c = m.clip('focused', 5.2)
    c.swing(lever, 0.1, 1.55, (0, 0, 90), hold=1.05)
    c.slide(disk, 0.35, 1.0, (0, 0, 12.5), hold=0.45, ease_out='out_back')
    c.wiggle(disk, 0.6, 0.5, amp=(0, 0, 14), cycles=1.5)
    c.squash(unit, 1.7, 0.07, 0.35)
    c.press(power, 1.75, depth=0.4, dur=0.2, axis=(0, 0, -1))
    c.show(mem, [(1.85, 2.4)], mem.out)
    c.show(busy, [(1.85, 2.0), (2.1, 2.3), (2.4, 2.55)], busy.out)
    for k, (t, ln) in enumerate(((2.65, lines[0]), (3.25, lines[1]))):
        c.press(ret, t - 0.08, depth=0.45, dur=0.18)
        c.show(ln, [(t, 4.55)], ln.out)
    c.press(ret, 3.85, depth=0.45, dur=0.18)
    c.hop(kb, 3.9, dur=0.4, height=1.0, squash=0.1)
    c.swing(unit, 4.05, 0.95, (10, 0, 0), hold=0.15, ease_out='out')
    return m


def x68_title(x, y, w, h):
    """A made-up shooting game's title in the X68000's colours: stars, a burning planet, the title."""
    ops = starfield(x, y, w, h, bg='#05031A')
    ops += [C(x + w / 2, y + h + 9, 13, '#C0401A'), C(x + w / 2, y + h + 9, 11.5, '#F07A2A'),
            R(x, y + 2, w, 7, '#20084A'), H(x, y + 8, w, '#E83A6A'), T(x + (w - 23) // 2, y + 3, 'ZEPHYR', '#50F0FF')]
    return ops


@card('x68000')
def x68000(mid):
    m = Model(mid, 'X68000', DESK, note='Sharp\'s X68000, its twin grey towers on their plinth with the handle '
              'between them, its display, keyboard and mouse; its focused clip hops each tower in turn, wheels a '
              'floppy out of the left tower and back in, then plays a made-up shooting game, firing on SPACE, and '
              'jumps both towers for joy')
    case, plinth = '#A9AAA5', '#7E8180'
    desk = m.part('desk', (0, 0, 0))
    unit = desk.part('unit', (-19.5, 0, 12))
    unit.box((-26.5, 0, -14), (-12.5, 3, 12), plinth, name='plinth',
             front=[R(1, 1, 2, 1, '#1A1A1C'), R(10, 1, 2, 1, '#D8402E')])
    unit.box((-20.5, 29, -6), (-18.5, 32.5, 6), '#757B7E', name='handle', top=[H(0, 2, 2, 'base-1')])
    unit.box((-20.5, 28, 9), (-18.5, 31, 12), case, name='bridge_front')
    unit.box((-20.5, 28, -14), (-18.5, 31, -11), case, name='bridge_back')
    left = unit.part('tower_l', (-23.5, 3, 12))
    lf = [R(1, 1, 4, 1, '#D8DCE0'), V(2, 4, 10, '#141416'), LED(4, 4, '#3A1A1A'), R(4, 12, 1, 2, 'base-1'),
          V(2, 16, 10, '#141416'), LED(4, 16, '#3A1A1A'), R(4, 24, 1, 2, 'base-1')]
    left.box((-26.5, 3, -14), (-20.5, 31, 12), case, name='left', front=lf,
             left=[VENTS(3, 3, 20, 22, 'base-0.8', period=2, vertical=True)])
    right = unit.part('tower_r', (-15.5, 3, 12))
    rf = [LED(2, 3, '#2A6A3A'), LED(2, 5, '#6A5A2A'), LED(2, 7, '#3AE060')]
    rf += [T(2, 11 + 4 * k, ch, '#5A5C60', tiny=True) for k, ch in enumerate('SHARP')]
    right.box((-18.5, 3, -14), (-12.5, 31, 12), case, name='right', front=rf,
              right=[VENTS(3, 3, 20, 22, 'base-0.8', period=2, vertical=True), T(2, 2, 'X68000', '#5A5C60')])
    disk = floppy525(left, 'disk', -24, 17.5, 6.5, size=9, side=True)
    busy = parts.light(left, 'busy', (-23, 26, 12), (-22, 27, 12), '#FF3A2C')
    stand = desk.part('stand', (5, 0, -6))
    stand.box((0, 0, -12), (10, 3, 0), '#B9BBB6', name='foot')
    mon = monitor(stand, 'monitor', 5, 3, 2, 30, 26, 22, '#C9CBC6', x68_title, inset=3, chin=3, bezel='#2A2A2C',
                  extra=[T(3, 21, 'SHARP', '#5A5C60')])
    x0, y0, x1, y1, z = mon.screen
    gw, gh = glass_size(mon)
    game = picture(mon, 'game', mon.screen, starfield(0, 0, gw, gh, bg='#05031A'))
    ship = figure(mon, 'ship', 'ship', {'#': '#E8F0FF'}, x0 + 10, y0 + 6, mon.screen)
    foe = figure(mon, 'foe', 'ghost', {'#': '#F04AA0'}, x0 + 10, y1 - 2, mon.screen)
    shot = figure(mon, 'shot', ['#', '#'], {'#': '#FFE040'}, x0 + 12, y0 + 8, mon.screen)
    kb = parts.keyboard(desk, 'keyboard', 7, 0, 20, 38, 12, '#8C9192', keys='#C4C8C6', gap='#5A5E60', h=2, back_h=2.6)
    space = parts.button(desk, 'space', (2, 2, 23.5), (12, 2.5, 24.5), '#C4C8C6')
    rat = mouse(desk, 'mouse', 30, 0, 20, '#97A3A6', w=4.5, d=7, h=1.6, buttons=2, clicks=False)

    c = m.clip('focused', 5.4)
    c.hop(left, 0.05, dur=0.42, height=2.2, squash=0.12)
    c.hop(right, 0.3, dur=0.42, height=2.2, squash=0.12)
    c.slide(disk, 0.75, 1.25, (0, 0, 10), hold=0.75, ease_out='out_back')
    c.pop(disk, 1.05, 0.6, (0, 3, 0), spin=(360, 0, 0))
    c.squash(left, 2.02, 0.07, 0.3)
    c.show(busy, [(2.05, 2.2), (2.3, 2.45), (2.55, 2.75)], busy.out)
    c.show(game, [(2.3, 4.55)], game.out)
    for f in (ship, foe):
        c.tween(f, 'position', 2.32, 0.02, f.out)
        c.tween(f, 'position', 4.53, 0.02, tuple(-v for v in f.out))
    c.tween(ship, 'position', 2.45, 0.3, (-5, 0, 0))
    c.tween(ship, 'position', 3.05, 0.3, (5, 0, 0))
    c.curve(foe, 'position', 2.35, 1.2, lambda u: (4 * math.sin(2 * math.pi * u), 0, 0))
    for t, dx in ((2.8, -5), (3.4, 0), (3.7, 0)):
        c.press(space, t - 0.03, depth=0.35, dur=0.15)
        shoot(c, shot, t, dx, 9)
    c.hide(foe, [(3.95, 4.55)])
    c.hop(rat, 3.6, dur=0.35, height=1, squash=0.12)
    c.hop(kb, 4.15, dur=0.4, height=1, squash=0.1)
    c.hop(left, 4.05, dur=0.55, height=3, squash=0.14)
    c.hop(right, 4.05, dur=0.55, height=3, squash=0.14)
    c.wiggle(stand, 4.15, 0.65, amp=(0, 0, 3), cycles=2)
    return m


def towns_menu(x, y, w, h):
    """The FM Towns waiting for a CD: its name in teal on a deep blue, a disc and the drive's prompt."""
    return [R(x, y, w, h, '#0A1A3A'), R(x, y, w, 2, '#2FA08C'), T(x + 2, y + 3, 'FM', '#E8F0F0'),
            T(x + 2, y + 9, 'TOWNS', '#4AD0B0'), C(x + w - 4, y + 5, 2.6, '#C8CCD2'), C(x + w - 4, y + 5, 0.9, '#0A1A3A'),
            H(x + 2, y + h - 3, w - 4, '#2FA08C')]


def towns_game(x, y, w, h):
    """A made-up CD game: a road racing into a sunset between hills."""
    ops = [R(x, y, w, h // 2, '#F08A3A'), R(x, y, w, 3, '#B03A6A'), C(x + w / 2, y + h // 2, 3, '#FFE070'),
           R(x, y + h // 2, w, h - h // 2, '#2A8A3A')]
    for j in range(h - h // 2):
        half = 1 + j
        ops += [H(x + w // 2 - half, y + h // 2 + j, 2 * half, '#4A4A50')]
        if j % 2:
            ops += [P(x + w // 2, y + h // 2 + j, '#F0F0F0')]
    return ops + [T(x + 1, y + 1, 'NOVA', '#FFFFFF')]


@card('fmtowns')
def fm_towns(mid):
    m = Model(mid, 'FM Towns', DESK, note='Fujitsu\'s FM Towns, its dark grey tower with the CD drive\'s ring and FM '
              'TOWNS on its side, beside its display, with its keyboard and pad; its focused clip presses OPEN, slides '
              'the tray out, spins a CD up off it and back down, takes it in, dances the level meter and races a '
              'made-up game on the pad')
    case, black, teal, slot = '#4A4E54', '#1E1F21', '#2FA08C', '#101012'
    desk = m.part('desk', (0, 0, 0))
    tower = desk.part('tower', (20.5, 0, 12))
    front = [R(2, 4, 11, 3, '#2A2C30'), H(3, 5, 8, slot), R(2, 8, 11, 3, '#2A2C30'), H(3, 9, 8, slot),
             R(1, 13, 13, 13, '#3A3E44'), C(7.5, 19.5, 5.6, '#141414'), C(7.5, 19.5, 3.6, '#24262A'),
             H(2, 19, 11, slot), R(1, 28, 13, 2, black), R(12, 31, 2, 1, '#B9BBBD')]
    tower.box((13, 0, -16), (28, 33, 12), case, name='case', front=front,
              right=[T(3, 4, 'FM', teal), T(3, 10, 'TOWNS', teal), VENTS(18, 20, 8, 10, 'base-0.8', period=2)],
              top=[VENTS(2, 2, 11, 8, 'base-0.8', period=2)])
    opener = parts.button(tower, 'open', (25.5, 5.6, 12), (27, 6.4, 12.5), '#B9BBBD')
    tray = tower.part('tray', (20.5, 13.6, 7))
    tray.box((15, 13.3, 1.5), (26, 13.9, 11.9), '#24262A', name='tray_bed', top=[C(5.5, 5.2, 4.2, '#18191C')])
    disc = parts.disc(tray, 'cd', 20.5, 13.9, 6.7, r=4.2, colour='#C8CCD2', label=('#E8E4F4', '#2FA08C'))
    meter = [parts.light(tower, f'level{k}', (15 + 2 * k, 4, 12), (16 + 2 * k, 5, 12), c)
             for k, c in enumerate(('#3AE060', '#3AE060', '#B8F040', '#FFB040', '#FF5A3A'))]
    mon = monitor(desk, 'monitor', -6, 0, 6, 32, 28, 22, '#5A5E64', towns_menu, inset=3, chin=4, bezel='#1E1F21',
                  extra=[T(3, 22, 'FUJITSU', '#B9BBBD')])
    x0, y0, x1, y1, z = mon.screen
    gw, gh = glass_size(mon)
    game = picture(mon, 'game', mon.screen, towns_game(0, 0, gw, gh))
    car = figure(mon, 'car', ['.##.', '####', '#..#'], {'#': '#E83A3A'}, x0 + gw / 2 - 2, y0 + 4, mon.screen)
    kb = parts.keyboard(desk, 'keyboard', -7, 0, 20, 34, 12, '#3E4248', keys='#C8CACC', gap='#2A2C30', h=2,
                        back_h=2.6)
    pad = parts.pad(desk, 'pad', 21.5, 0, 21, 10, 5, '#3A3E44', h=1.4,
                    top=[R(7, 1, 1, 1, '#C83A3A'), R(8, 3, 1, 1, '#C83A3A'), H(4, 2, 2, '#8A8E94')],
                    grips=[(-3.5, 3, 2), (3.5, 3, 2)])
    dpad = parts.cross(pad, 'dpad', 18.5, 1.4, 21, size=3, h=0.4, colour='#1E1F21')

    c = m.clip('focused', 5.2)
    c.press(opener, 0.05, depth=0.35, dur=0.18, axis=(0, 0, -1))
    c.slide(tray, 0.2, 1.65, (0, 0, 11), hold=1.05, ease_out='out_back')
    c.pop(disc, 0.55, 0.95, (0, 9, 0), spin=(0, 720, 0))
    c.squash(tower, 1.88, 0.07, 0.35)
    spans = {0: [(2.0, 3.7)], 1: [(2.1, 2.6), (2.8, 3.5)], 2: [(2.2, 2.45), (2.85, 3.3)], 3: [(2.25, 2.4), (2.9, 3.15)],
             4: [(2.95, 3.1)]}
    for k, lamp in enumerate(meter):
        c.show(lamp, spans[k], lamp.out)
    c.show(game, [(2.05, 4.4)], game.out)
    c.tween(car, 'position', 2.08, 0.02, car.out)
    c.curve(car, 'position', 2.3, 2.0, lambda u: (5 * math.sin(2 * math.pi * 1.5 * u) * math.sin(math.pi * u), 0, 0))
    c.tween(car, 'position', 4.38, 0.02, tuple(-v for v in car.out))
    c.curve(dpad, 'rotation', 2.3, 2.0, lambda u: (0, 0, -14 * math.sin(2 * math.pi * 1.5 * u) * math.sin(math.pi * u)))
    c.wiggle(pad, 2.4, 1.6, amp=(0, 0, 5), cycles=3)
    c.hop(tower, 3.9, dur=0.55, height=2.5, squash=0.12)
    c.hop(pad, 4.0, dur=0.45, height=1.5, squash=0.12)
    c.hop(kb, 4.1, dur=0.4, height=1, squash=0.1)
    c.wiggle(mon, 4.1, 0.6, amp=(0, 0, 3), cycles=2)
    return m
