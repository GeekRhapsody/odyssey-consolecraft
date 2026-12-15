"""Other Western consoles: the 3DO, the CD-i, the Amiga CD32 and the CDTV, the Vectrex, the ColecoVision, the
Intellivision, the Odyssey², the Channel F and the GX4000."""
import math

from craft import (TABLE, DESK, BTN, C, DIAG, DOTS, F, H, LABEL, P, PICTURE, R, SLOT, T, V, VENTS, WOOD, Model, parts,
                   video)
from systems import card

SIDES = ('front', 'back', 'left', 'right')


def round_slab(part, name, cx, y, cz, r, h, colour, top=()):
    """A round slab lying flat, the blocky way, added to part: two crossed arms under a square a little higher, so the
    square's printed top covers the arms where they cross. Returns the part."""
    a, b, c = round(2 * r), round(2 * r * 0.72), round(2 * r * 0.4)
    for i, (w, d, lift) in enumerate(((a, c, 0.0), (c, a, 0.01), (b, b, 0.02))):
        ops = list(top) if i == 2 else [H(1, 0, max(1, w - 2), 'base+1')]
        part.box((cx - w / 2, y + lift, cz - d / 2), (cx + w / 2, y + h + lift, cz + d / 2), colour, rim=False,
                 name=f'{name}_{i}', top=ops, flat=SIDES)
    return part


def reading(parent, name, frm, to, text, fg, bg, inset=0.0):
    """A display's reading, dark at rest: a panel of the display's colour with the text lit on it, sunk just under the
    front surface its rectangle is on (as parts.light sinks a lamp); the clip's show(lamp, ..., lamp.out) lights it.
    Readings sharing a display each take a different inset, so no two of their faces lie in one plane."""
    (x0, y0, _), (x1, y1, z) = frm, to
    i = inset
    part = parent.part(name, ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.2))
    part.box((x0 + i, y0 + i, z - 0.4 - i), (x1 - i, y1 - i, z - 0.02 - i), bg, rim=False, name=f'{name}_glow',
             front=[T('c', 'c', text, fg)], flat=('back', 'left', 'right', 'top', 'bottom'))
    part.out = (0, 0, 0.46)
    return part


@card('3do')
def threedo(mid):
    m = Model(mid, '3DO', TABLE, note='a Panasonic FZ-1 and its controller; its focused clip presses POWER and lights '
              'READY, slides the tray out, bounces the CD off it in a spin and takes it back in while ACCESS flickers, '
              'then plays on the D-pad, A, B and C')
    black, plate, copper = '#2B2B30', '#34343A', '#C08058'
    body = m.part('body', (0, 0, -13))
    body.box((-21, 0.02, -30), (21, 8, 4), black, name='shell',
             front=[P(9, 4, '#1E3A22'), P(32, 4, '#3A2A12')],
             left=[VENTS(10, 2, 14, 4, 'base-1', period=2)], right=[VENTS(10, 2, 14, 4, 'base-1', period=2)])
    ribs = [VENTS(0, 1, 7, 8, 'base-1.2', period=2, vertical=True)]
    for x0 in (-23, 16):
        for z0 in (-32, -1):
            body.box((x0, 0, z0), (x0 + 7, 9.2, z0 + 7), black, name=f'pillar{x0}{z0}', front=ribs, back=ribs,
                     left=ribs, right=ribs, top=[F(0, 0, 7, 7, 'base-0.6')])
    body.box((-18, 8, -27), (18, 9.6, 1), plate, name='lid',
             top=[T('c', 9, 'PANASONIC', '#6E6E7A'), T('c', 16, 'R.E.A.L', '#585864')])
    tray = body.part('tray', (0, 2.5, 4))
    tray.box((-10, 2.5, 4), (10, 7.5, 4.6), '#18181C', name='tray_front', rim=False, front=[T('c', 0, '3DO', '#D8B060')])
    tray.box((-9, 3.5, -14), (9, 4.5, 3.9), '#222226', name='tray_bed', top=[C(9, 9, 7.6, '#16161A')])
    cd = parts.disc(tray, 'cd', 0, 4.52, -5, r=7, colour='#C8D0DC', label=('#3A2A70', '#E8C040'))
    power = parts.button(body, 'power', (-15.5, 5, 4), (-12.5, 6, 4.6), copper, front=[H(0, 0, 3, 'base+1')])
    eject = parts.button(body, 'open', (12.5, 5, 4), (15.5, 6, 4.6), copper, front=[H(0, 0, 3, 'base+1')])
    ready = parts.light(body, 'ready', (-12, 3, 0), (-11, 4, 4), '#4CFF6A')
    access = parts.light(body, 'access', (11, 3, 0), (12, 4, 4), '#FFB028')

    # the FZ-JP1X: two round ends on a bar, the D-pad's disc on the left, A, B and C rising to the right
    pad = m.part('pad', (-14, 0, 17))
    grey = '#26262B'
    round_slab(pad, 'lobe_l', -21, 0, 17, 5, 2.4, grey, top=[C(3.5, 3.5, 3.4, '#3E3E46')])
    round_slab(pad, 'lobe_r', -7, 0, 17, 5, 2.4, grey)
    pad.box((-21, 0.03, 13), (-7, 2.2, 18), grey, name='pad_bar',
            top=[R(4, 2, 2, 1, '#5A5A62'), R(8, 2, 2, 1, '#5A5A62')])
    dpad = parts.cross(pad, 'dpad', -21, 2.44, 17, size=5, h=0.5, colour='#8E8E96')
    keys = [parts.button(pad, k, (x - 1, 2.44, z - 1), (x + 1, 3, z + 1), '#9A9AA2', top=[BTN(0, 0, 'base', 2)])
            for k, (x, z) in (('a', (-9.5, 19)), ('b', (-7, 17)), ('c', (-4.5, 15)))]

    c = m.clip('focused', 5.0)
    c.press(power, 0.1, depth=0.5, axis=(0, 0, -1))
    c.show(ready, [(0.3, 4.85)], ready.out)
    c.press(eject, 0.55, depth=0.5, axis=(0, 0, -1))
    c.slide(tray, 0.7, 2.6, (0, 0, 14), hold=1.3)
    c.hop(cd, 1.38, dur=1.05, height=11, squash=0.3, spin=(0, 360, 0), lean=(18, 0, 0))
    c.show(access, [(2.75, 2.9), (3.0, 3.15), (3.25, 3.45), (3.55, 3.65)], access.out)
    c.squash(body, 3.3, 0.08, 0.35)
    c.wiggle(dpad, 3.35, 1.0, amp=(12, 0, 12), cycles=2)
    for k, key in enumerate(keys):
        c.press(key, 3.5 + 0.22 * k, depth=0.4)
    c.hop(pad, 4.2, dur=0.6, height=3.5, squash=0.2, lean=(0, 0, 10))
    return m


@card('cdimono1')
def cdi(mid):
    m = Model(mid, 'CD-i', TABLE, note='a Philips CD-i 220 and its gamepad; its focused clip presses OPEN, slides the '
              'tray out and tosses the disc up rolling over, takes it in, and the display lights CD-I and then the '
              'tracks while the thumbpad and buttons 1 and 2 are played')
    grey = '#55565C'
    body = m.part('body', (0, 0, -17))
    vents = [VENTS(31, 3, 18, 12, 'base-1.2', period=2, vertical=True)]
    body.box((-26, 0, -34), (26, 9, 0), grey, name='case', top=vents,
             front=[H(0, 1, 52, 'base-0.8'), R(23, 2, 6, 6, 'base-0.4'), BTN(26, 3, 'base+0.8', 2),
                    BTN(26, 6, 'base+0.8', 2), R(29, 1, 16, 6, '#1C0C0E'), T(30, 2, 'CD-I', '#6A2418'),
                    H(29, 7, 16, 'base-1'), R(45, 2, 7, 6, 'base-0.4'), R(46, 6, 2, 1, 'base+0.8'),
                    R(49, 6, 2, 1, 'base+0.8')])
    tray = body.part('tray', (-13.5, 1.5, 0))
    tray.box((-24, 1.5, -0.6), (-3, 7.5, 0.35), grey, name='tray_front',
             front=[DOTS(2, 1, 9, 1, '#2A2A30', period=2), C(3, 3.5, 1.2, '#9A9AA2'),
                    T(1, 3, 'PHILIPS', '#E8E8EC', tiny=True)])
    tray.box((-22, 3, -16), (-5, 4, -0.6), '#3A3B40', name='tray_bed', top=[C(8.5, 8, 6.6, '#2A2A30')])
    cd = parts.disc(tray, 'cd', -13.5, 4.02, -8, r=6, colour='#D0D6E0', label=('#E8E2D0', '#2A70C0'))
    eject = parts.button(body, 'open', (-2.5, 2, 0), (-0.5, 3, 0.5), '#6A6B72')
    power = parts.button(body, 'onoff', (20, 6, 0), (25, 7, 0.5), '#6A6B72')
    shown = [reading(body, f'reading_{k}', (3, 2, 0), (19, 7, 0), text, '#FF6A40', '#24090A', inset=0.02 * k)
             for k, text in enumerate(('CD-I', '01', '02'))]

    # the gamepad: a bar with a round grip at each end, the thumbpad on the left, buttons 1 and 2 on the right; far
    # enough in front for the tray to slide out clear of it
    pad = m.part('pad', (-7, 0, 18))
    dark = '#5E5F66'
    round_slab(pad, 'grip_l', -14, 0, 19, 4.5, 2.4, dark, top=[C(3, 3, 2.9, '#46474E')])
    round_slab(pad, 'grip_r', 0, 0, 19, 4.5, 2.4, dark)
    pad.box((-14, 0.03, 15), (0, 2.2, 19), dark, name='pad_bar', top=[T('c', 1, 'CDI', '#7A7B84')])
    thumb = round_slab(pad.part('thumbpad', (-14, 2.44, 19)), 'thumbpad', -14, 2.44, 19, 2.4, 0.6, '#3A3B42',
                       top=[C(1.5, 1.5, 0.8, '#6A6B74')])
    thumb.kind = 'button'   # rocked into its grip, as a D-pad is (check.py lets it go a little way)
    one = parts.button(pad, 'b1', (-3, 2.44, 19), (-1, 3, 21), '#3A3B42', top=[BTN(0, 0, 'base', 2)])
    two = parts.button(pad, 'b2', (-0.5, 2.44, 17), (1.5, 3, 19), '#3A3B42', top=[BTN(0, 0, 'base', 2)])

    c = m.clip('focused', 5.2)
    c.press(eject, 0.1, depth=0.4, axis=(0, 0, -1))
    c.slide(tray, 0.3, 2.4, (0, 0, 14), hold=1.2)
    c.pop(cd, 0.95, 1.05, (0, 12, 0), spin=(0, 0, 360))
    c.squash(body, 2.7, 0.08, 0.35)
    c.press(power, 2.6, depth=0.4, axis=(0, 0, -1))
    for lamp, span in zip(shown, ((2.8, 3.45), (3.5, 4.2), (4.25, 5.0))):
        c.show(lamp, [span], lamp.out)
    c.curve(thumb, 'rotation', 3.0, 1.4, lambda u: (12 * math.sin(4 * math.pi * u) * math.sin(math.pi * u), 0,
                                                    12 * math.cos(4 * math.pi * u) * math.sin(math.pi * u)))
    c.presses(one, (3.2, 3.7), depth=0.4)
    c.presses(two, (3.45, 3.95), depth=0.4)
    c.wiggle(pad, 3.1, 1.2, amp=(0, 0, 8), cycles=2)
    c.hop(pad, 4.4, dur=0.55, height=3, squash=0.15)
    return m


@card('amigacd32')
def cd32(mid):
    m = Model(mid, 'Amiga CD32', TABLE, note='the charcoal Amiga CD32 and its pad; its focused clip lights the power, '
              'swings the lid wide, sends the CD up in a spin and down into the well, shuts the lid with a bump, '
              'flickers the CD light and runs over the pad\'s coloured buttons as it tilts')
    charcoal = '#3A3B41'
    body = m.part('body', (0, 0, -13))
    body.box((-25, 0, -28), (25, 6, 0), charcoal, name='case',
             top=[VENTS(28, 8, 20, 11, 'base-1.2', period=2), T(28, 21, 'AMIGA', '#D8402E'), T(30, 2, 'CD32', '#DCDCE0')])
    body.box((-25, 0, 0), (25, 4, 3), charcoal, name='front',
             front=[P(36, 1, '#3A1410'), P(38, 1, '#3A2A10'), R(41, 2, 5, 1, '#2A2B30'), P(43, 2, '#9A9AA2'),
                    C(48, 1.5, 0.9, '#121216')])
    # hinged along its top's back edge: opened this wide about its bottom edge, its back would swing down into the case
    lid = body.part('lid', (-12, 7.52, -24.5))
    round_slab(lid, 'lid_disc', -12, 6.02, -13, 11.5, 1.5, '#34353B',
               top=[C(8.5, 8.5, 8.2, '#18181C'), R(0, 0, 17, 8, 'base'), T('c', 2, '32', '#C8C8CE'), H(3, 9, 4, '#3C3C46')])
    cd = parts.disc(body, 'cd', -12, 4.6, -13, r=8.5, colour='#C6CEDA', label=('#1E5A9A', '#F0F0F0'))
    power = parts.button(body, 'power', (6, 0.5, 3), (9, 3.5, 3.6), '#2C2D33', front=[BTN(0, 0, 'base+0.6', 3)])
    lamp = parts.light(body, 'power_lamp', (11, 2, 0), (12, 3, 3), '#FF3A2A')
    cd_lamp = parts.light(body, 'cd_lamp', (13, 2, 0), (14, 3, 3), '#FFB028')

    # the pad: a bar between two round grips, the D-pad on the left, four coloured buttons in a diamond on the right
    pad = m.part('pad', (-12, 0, 18))
    dark = '#35363C'
    round_slab(pad, 'grip_l', -21, 0, 18, 4.5, 2.4, dark)
    round_slab(pad, 'grip_r', -4, 0, 18, 5, 2.4, dark)
    pad.box((-21, 0.03, 14), (-4, 2.2, 18), dark, name='pad_bar', top=[T('c', 1, 'AMIGA', '#C03A2C', tiny=True)])
    dpad = parts.cross(pad, 'dpad', -21, 2.44, 18, size=5, h=0.5, colour='#1E1E22')
    run = []
    for k, (x, z, col) in enumerate(((-6.5, 18, '#3AA64A'), (-4, 15.5, '#F2C230'), (-1.5, 18, '#2F5FD0'),
                                     (-4, 20.5, '#D0342C'))):
        run.append(parts.button(pad, f'btn{k}', (x - 1, 2.44, z - 1), (x + 1, 3, z + 1), col, top=[BTN(0, 0, 'base', 2)]))

    c = m.clip('focused', 4.8)
    c.press(power, 0.05, depth=0.4, axis=(0, 0, -1))
    c.show(lamp, [(0.15, 4.7)], lamp.out)
    c.swing(lid, 0.3, 2.0, (-118, 0, 0), hold=0.8)
    c.pop(cd, 0.75, 1.0, (0, 15, 2), spin=(0, 720, 0))
    c.squash(body, 2.3, 0.14, 0.42)
    c.show(cd_lamp, [(2.45, 2.6), (2.7, 2.8), (2.9, 3.1), (3.2, 3.3), (3.45, 3.7)], cd_lamp.out)
    for k in range(7):
        c.press(run[k % 4], 2.6 + 0.2 * k, depth=0.4)
    c.wiggle(dpad, 2.7, 1.2, amp=(10, 0, 10), cycles=3)
    c.curve(pad, 'rotation', 2.5, 1.6, lambda u: (5 * math.sin(2 * math.pi * u), 0,
                                                  9 * math.sin(3 * math.pi * u) * math.sin(math.pi * u)))
    c.hop(pad, 4.2, dur=0.5, height=2.5, squash=0.14)
    return m


@card('cdtv')
def cdtv(mid):
    m = Model(mid, 'Commodore CDTV', TABLE, note='the black Commodore CDTV on its silver feet and its remote; its '
              'focused clip switches on and lights the display, slides the caddy out and flips it over, takes it '
              'back in while the yellow light flickers, and counts the track\'s time as the remote rises to aim at it '
              'and plays')
    black, silver = '#1E1E23', '#B8BCC4'
    body = m.part('body', (0, 0, -16))
    body.box((-27, 2, -32), (27, 11, 0), black, name='case',
             front=[P(6, 2, '#163A1C'), C(3, 6, 1, '#060608'), T(18, 1, 'CD', '#8A8A94', tiny=True), SLOT(10, 4, 20, 2),
                    R(32, 2, 15, 5, '#05050B'), P(48, 3, '#3A3010'), R(49, 5, 2, 1, 'base+1.2'), R(52, 5, 2, 1, 'base+1.2'),
                    R(49, 7, 2, 1, 'base+1.2'), R(52, 7, 2, 1, 'base+1.2')],
             top=[VENTS(30, 3, 21, 14, 'base+0.7', period=2), T(-17, -7, 'CDTV', '#C8C8D0')])
    for x0 in (-24, 20):
        for z0 in (-29, -6):
            body.box((x0, 0, z0), (x0 + 4, 2, z0 + 4), silver, name=f'foot{x0}{z0}', rim=False,
                     top=[R(0, 0, 4, 1, 'base+1')], flat=SIDES)
    power = parts.button(body, 'power', (-26, 8, 0), (-22, 10, 0.6), '#3A3A42', front=[H(0, 0, 4, 'base+1')])
    eject = parts.button(body, 'eject', (-1, 3, 0), (2, 4, 0.5), '#3A3A42')
    green = parts.light(body, 'power_lamp', (-21, 8, 0), (-20, 9, 0), '#4CFF5A')
    yellow = parts.light(body, 'busy_lamp', (21, 7, 0), (22, 8, 0), '#FFD030')
    shown = [reading(body, f'reading_{k}', (5, 4, 0), (20, 9, 0), text, '#5AC8FF', '#05050B', inset=0.02 * k)
             for k, text in enumerate(('CDTV', '0:01', '0:02', '0:03'))]
    # the caddy: a flat black case, the disc showing through its window
    caddy = body.part('caddy', (-7, 6, -10))
    caddy.box((-16, 5, -20), (2, 7, -1), '#26262C', name='caddy_case', flat=('left', 'right', 'back'),
              top=[R(2, 1, 14, 15, '#3A4250'), C(9, 9, 6.5, '#C8D0DC'), C(9, 9, 4.8, '#C04848'), R(3, 8, 12, 2, '#F0D040'),
                   C(9, 9, 1.2, '#3A4250'), H(3, 2, 4, '#7A8698')],
              front=[H(6, 0, 6, 'base+1.5')])

    # the remote: its joypad at the left, a field of keys, A and B at the right
    remote = m.part('remote', (-11, 0, 17))
    keys = [R(8 + 3 * i, 1 + 2 * j, 2, 1, '#D04040' if (i, j) == (5, 0) else '#8A8A94') for i in range(6) for j in range(3)]
    remote.box((-24, 0, 10), (2, 2, 17), '#1A1A1F', name='remote_body', top=keys + [C(4, 3.5, 3, '#2A2A30')])
    dpad = parts.cross(remote, 'joypad', -20, 2.02, 13.5, size=5, h=0.5, colour='#8E8E98')
    btn_a = parts.button(remote, 'btn_a', (-4.5, 2.02, 12.5), (-2.5, 2.6, 14.5), '#5A5A64', top=[BTN(0, 0, 'base', 2)])
    btn_b = parts.button(remote, 'btn_b', (-1.5, 2.02, 12.5), (0.5, 2.6, 14.5), '#5A5A64', top=[BTN(0, 0, 'base', 2)])

    c = m.clip('focused', 5.2)
    c.press(power, 0.1, depth=0.5, axis=(0, 0, -1))
    c.show(green, [(0.25, 5.0)], green.out)
    c.show(shown[0], [(0.3, 1.2)], shown[0].out)
    c.press(eject, 0.5, depth=0.4, axis=(0, 0, -1))
    c.slide(caddy, 0.65, 2.6, (0, 0, 17), hold=1.2)
    c.pop(caddy, 1.4, 1.05, (0, 8, 0), spin=(360, 0, 0))
    c.show(yellow, [(0.7, 0.8), (0.9, 1.0), (3.3, 3.45), (3.55, 3.7), (3.8, 3.95)], yellow.out)
    c.squash(body, 3.25, 0.08, 0.35)
    for lamp, span in zip(shown[1:], ((3.4, 3.9), (3.9, 4.4), (4.4, 5.0))):
        c.show(lamp, [span], lamp.out)
    c.slide(remote, 2.9, 2.0, (0, 2.5, 0), hold=1.0)
    c.swing(remote, 2.9, 2.0, (18, 0, 0), hold=1.0)
    c.presses(btn_a, (3.4, 3.9), depth=0.4)
    c.press(btn_b, 3.65, depth=0.4)
    c.presses(dpad, (3.5, 3.75), depth=0.4)
    return m


SHIP = ['..#..', '.#.#.', '#...#', '##.##']
ROCK = ['.##.', '#..#', '#..#', '.##.']


@card('vectrex')
def vectrex(mid):
    m = Model(mid, 'Vectrex', DESK, note='the black Vectrex, a vector picture on its tube, its controller on the table '
              'in front; its focused clip runs over buttons 1 to 4, weaves the ship across the tube with the stick, '
              'fires at the rock, which bursts as the cabinet jolts, and brings it back')
    black, line = '#1C1C21', '#D8F0FF'
    cab = m.part('cabinet', (0, 0, -14))
    cab.box((-14, 0, -27), (14, 9, -5), black, name='base',
            front=[VENTS(3, 2, 14, 6, '#0C0C10', period=2), C(21, 6, 1.2, '#3A3A42'), C(25, 6, 1.2, '#3A3A42'),
                   R(20, 2, 3, 2, '#0C0C10')])
    def sky(x, y, w, h, t=0.0, length=0.0):
        """The tube's picture: a starfield over a range of vector mountains; while it plays, the stars drift by and
        twinkle."""
        s = video.loop_shift(t, length, w, 2.0)
        bright = not video.blink(t, length, 0.7)
        ops = [R(x, y, w, h, '#04050A')]
        for k, (sx, sy) in enumerate(((3, 3), (8, 2), (16, 4), (20, 8), (2, 10), (12, 7), (5, 15), (18, 14))):
            ops.append(P(x + (sx - s) % w, y + sy, line if bright and k % 3 == 0 else '#7080A8'))
        return ops + [DIAG(x, y + 25, 3, line), DIAG(x + 3, y + 23, 3, line, rising=False),
                      DIAG(x + 6, y + 25, 4, line), DIAG(x + 10, y + 22, 4, line, rising=False),
                      DIAG(x + 14, y + 25, 3, line), DIAG(x + 17, y + 23, 3, line, rising=False),
                      DIAG(x + 20, y + 25, 2, line)]
    sky.moves = True

    cab.box((-15, 9, -28), (15, 44, -4), black, name='tube', front=[PICTURE(4, 6, 22, 26, sky)],
            right=[H(4, 3, 18, 'base+0.6')])
    cab.box((-15, 38, -4), (15, 44, 0), black, name='hood_top',
            front=[T('c', 1, 'VECTREX', '#C8C8D0'), H(1, 4, 28, '#6A6A74')])
    cab.box((-15, 9, -4), (15, 12, 0), black, name='hood_bottom')
    cab.box((-15, 12, -4), (-11, 38, 0), black, name='hood_left')
    cab.box((11, 12, -4), (15, 38, 0), black, name='hood_right')
    ship = parts.pixels(cab, 'ship', SHIP, {'#': line}, -2, 22, -3.98)
    rock = cab.part('rock', (0.5, 33, -3.8))
    burst = parts.pixels(rock, 'rock_burst', ROCK, {'#': '#FFE070'}, -1.5, 35, -3.98, pivot=(0.5, 33, -3.8))
    shot = cab.part('shot', (0.5, 23, -4.8))
    flight = parts.pixels(shot, 'shot_flight', ['#', '#'], {'#': '#FFFFFF'}, 0, 24, -5.0)

    # the controller, its stick at the left and buttons 1 to 4 in a row
    pad = m.part('pad', (0, 0, 9))
    pad.box((-14, 0, 4), (14, 3, 13), black, name='pad_body',
            top=[H(2, 7, 24, '#7A7A84'), C(5, 4.5, 2.6, '#101014')])
    stick = pad.part('stick', (-9, 3, 8.5))
    stick.box((-9.4, 3, 8.1), (-8.6, 7, 8.9), '#2A2A30', rim=False, name='stick_shaft')
    stick.box((-9.7, 7, 7.8), (-8.3, 8.2, 9.2), '#E8DCC0', rim=False, name='stick_knob')
    keys = [parts.button(pad, f'btn{k + 1}', (x - 1, 3, 7.5), (x + 1, 3.6, 9.5), '#2E2E35', top=[BTN(0, 0, 'base+0.6', 2)])
            for k, x in enumerate((-1, 2.5, 6, 9.5))]

    c = m.clip('focused', 5.0)
    for k, key in enumerate(keys):
        c.press(key, 0.15 + 0.17 * k, depth=0.45)
    c.path(ship, 0.9, 1.7, [(-5, 1, 0), (-7, 4, 0), (1, 5, 0), (7, 2, 0), (4, 0, 0)])
    c.curve(stick, 'rotation', 0.9, 1.7, lambda u: (8 * math.sin(2 * math.pi * u), 0,
                                                    22 * math.sin(3 * math.pi * u) * math.sin(math.pi * u)))
    c.press(keys[0], 2.7, depth=0.45)
    c.show(shot, [(2.72, 3.08)], (0, 0, 1.02))
    c.tween(flight, 'position', 2.72, 0.34, (0, 7, 0), ease='linear')
    c.tween(flight, 'position', 3.15, 0.1, (0, -7, 0))
    c.curve(burst, 'scale', 2.98, 0.24, lambda u: (0.9 * math.sin(math.pi * u),) * 3)
    c.hide(rock, [(3.1, 4.3)])
    c.curve(burst, 'scale', 4.3, 0.5, lambda u: ((-0.7 * (1 - u) ** 3 + 0.3 * math.sin(math.pi * u)),) * 3)
    c.squash(cab, 3.08, 0.05, 0.4)
    c.shake(cab, 3.08, 0.45, amp=(0.6, 0, 0), cycles=5)
    c.path(ship, 3.4, 0.9, [(0, 3, 0), (3, 5, 0), (0, 7, 0), (-3, 5, 0), (0, 3, 0)])
    c.hop(pad, 4.3, dur=0.55, height=2.5, squash=0.14)
    return m


RAINBOW = ('#E83A30', '#F08A20', '#F2D028', '#46B048', '#3A78E0', '#8A4AC8')


def coleco_pad(parent, name, cx, y, cz, rot=(0, 0, 0), keys=True):
    """A ColecoVision controller lying on its back along z, its knob at the far end (-z) and its twelve keys towards
    the near end. Its knob (.knob) and, with keys, two of its keys (.keys) are parts, for the clip to move (every part
    must move: see round_slab)."""
    part = parent.part(name, (cx, y, cz), rot)
    keypad = [R(1 + 2 * i, 7 + 2 * j, 1, 1, '#E8E8EC') for i in range(3) for j in range(4)]
    part.box((cx - 3.5, y, cz - 8), (cx + 3.5, y + 3, cz + 8), '#1A1A1F', name=f'{name}_body',
             top=[C(3.5, 2.5, 2.6, '#0C0C10'), R(0, 6, 7, 9, '#101014')] + keypad,
             left=[R(2, 0, 2, 1, '#3A3A44')], right=[R(12, 0, 2, 1, '#3A3A44')])
    knob = part.part(f'{name}_knob', (cx, y + 3, cz - 5.5))
    knob.box((cx - 0.6, y + 3, cz - 6.1), (cx + 0.6, y + 4.2, cz - 4.9), '#1A1A1F', rim=False, name=f'{name}_post')
    round_slab(knob, f'{name}_cap', cx, y + 4.2, cz - 5.5, 1.8, 0.9, '#22222A', top=[C(1.5, 1.5, 1.2, '#C8CCD4')])
    part.knob, part.keys = knob, []
    if keys:
        for k, (i, j) in enumerate(((0, 0), (1, 1))):
            x, z = cx - 2.5 + 2 * i, cz - 1 + 2 * j
            part.keys.append(parts.button(part, f'{name}_key{k}', (x, y + 3.02, z), (x + 1, y + 3.42, z + 1), '#F4F4F8'))
    return part


@card('colecovision')
def colecovision(mid):
    m = Model(mid, 'ColecoVision', TABLE, note='the black ColecoVision, one controller in its bay and the other in '
              'front; its focused clip pushes the cartridge home, slides the power switch ON, sends the docked '
              'controller leaping out of its bay in a spin and back, circles the other one\'s knob and taps its keys, '
              'then presses RESET')
    black, silver = '#1C1C21', '#C4C8CE'
    body = m.part('body', (0, 0, -16))
    logo = [T(2 + 4 * k, 0, ch, RAINBOW[k % 6]) for k, ch in enumerate('COLECOVISION')]
    body.box((-29, 0, -32), (29, 6, 0), black, name='base', front=[R(1, 0, 56, 5, silver)] + logo,
             top=[R(2, 2, 24, 13, 'base-0.6')])
    body.box((20, 0, 0), (28, 3, 3), black, name='flap', front=[H(0, 0, 8, 'base+1')])
    body.box((-29, 6, -17), (-3, 9, 0), black, name='deck_left', top=[VENTS(1, 2, 24, 13, 'base-1', period=2)])
    body.box((-3, 6, -32), (29, 9, 0), black, name='deck_right',
             top=[VENTS(2, 1, 28, 15, 'base-1', period=2), R(4, 3, 24, 11, 'base+0.35'), R(5, 18, 18, 5, '#0A0A0E'),
                  R(2, 24, 28, 3, silver)])
    body.box((-29, 6, -32), (-27, 9, -17), black, name='bay_wall')
    body.box((-27, 6, -32), (-3, 9, -30), black, name='bay_back')
    cart = body.part('cart', (11, 3, -11.5))
    cart.box((3, 3, -13), (19, 13, -10), '#2A2A30', name='cart_shell',
             front=[LABEL(1, 0, 14, 4, bg='#E8E0C8', art=('#C03A30', '#F0D040', '#3060C0'))],
             top=[VENTS(1, 'c', 14, 1, 'base-1.2', period=2, vertical=True)])
    power = parts.button(body, 'power', (-1, 9.02, -7.5), (1.5, 9.6, -5.5), '#2A2A30')
    reset = parts.button(body, 'reset', (24, 9.02, -7.5), (26, 9.6, -5.5), '#2A2A30')
    dock = coleco_pad(body, 'dock', -16, 6, -23.5, rot=(0, 90, 0), keys=False)
    pad = coleco_pad(m.turn, 'pad', -24, 0, 13)

    c = m.clip('focused', 5.0)
    c.press(cart, 0.1, depth=1.6, dur=0.35)
    c.squash(body, 0.3, 0.1, 0.4)
    c.tween(power, 'position', 0.6, 0.15, (2.5, 0, 0))
    c.tween(power, 'position', 4.7, 0.15, (-2.5, 0, 0))
    c.hop(dock, 0.9, dur=1.1, height=12, squash=0.2, spin=(0, 360, 0))
    c.wiggle(dock.knob, 1.2, 0.8, amp=(25, 0, 25), cycles=2)
    c.curve(pad.knob, 'rotation', 2.2, 1.5, lambda u: (18 * math.cos(4 * math.pi * u) * math.sin(math.pi * u), 0,
                                                       18 * math.sin(4 * math.pi * u) * math.sin(math.pi * u)))
    for k, key in enumerate(pad.keys):
        c.presses(key, (2.5 + 0.5 * k, 3.25 + 0.3 * k), depth=0.3)
    c.press(reset, 3.95, depth=0.4)
    c.hop(pad, 4.2, dur=0.6, height=3, squash=0.18, lean=(0, 0, 8))
    return m


def intv_pad(parent, name, x0, y, z0):
    """An Intellivision controller lying in its dock along x: its keypad at the left, its gold disc (.disc, a part a
    clip can rock) at the right."""
    part = parent.part(name, (x0 + 12, y, z0 + 3.5))
    keys = [R(2 + 2 * i, 1 + 2 * j, 1, 1, '#E8D8B0') for i in range(4) for j in range(3)]
    part.box((x0, y, z0), (x0 + 24, y + 2, z0 + 7), '#2E2824', name=f'{name}_body', top=[R(1, 0, 9, 7, '#1E1A17')] + keys)
    disc = part.part(f'{name}_disc', (x0 + 18, y + 2, z0 + 3.5))
    round_slab(disc, f'{name}_disc', x0 + 18, y + 2.02, z0 + 3.5, 3, 0.5, '#D8C090',
               top=[C(2, 2, 1.6, 'base+0.8'), P(1, 1, '#FFF4D0')])
    part.disc = disc
    return part


@card('intellivision')
def intellivision(mid):
    m = Model(mid, 'Intellivision', TABLE, note='Mattel\'s Intellivision, its two controllers docked in its top, the '
              'wood-grain front and gold strips; its focused clip slides the cartridge out of its right end with a '
              'flip and back in, switches on, and lifts the right controller out of its dock, tipping it towards you '
              'while its disc rocks, before it settles back')
    brown, gold, wood = '#3A332E', '#D8C6A2', '#6E3E22'
    body = m.part('body', (0, 0, -14))
    body.box((-30, 0, -28), (30, 5, 0), brown, name='base', front=[WOOD(0, 0, 60, 5, wood)],
             top=[VENTS(26, 8, 8, 9, 'base-1', period=2)], right=[R(11, 0, 12, 5, '#0E0C0A')])
    body.box((-30, 5, -28), (30, 7, -21), brown, name='back', top=[R(1, 1, 58, 5, gold)])
    body.box((-30, 5, -11), (30, 7, 0), brown, name='front', front=[WOOD(0, 0, 60, 2, wood)],
             top=[R(1, 1, 58, 8, gold), T(2, 3, 'INTELLIVISION', '#4A3A2C'), R(54, 3, 2, 2, '#2A2420'),
                  R(57, 3, 2, 2, '#2A2420')])
    cart = body.part('cart', (30, 2.5, -17))
    cart.box((26, 1, -22), (34, 4, -12), '#2A2622', name='cart_shell',
             top=[R(4, 1, 3, 8, '#E8E0C8'), V(5, 2, 6, '#C03A30')], right=[H(1, 1, 8, 'base+1.2')])
    reset = parts.button(body, 'reset', (24, 7.02, -8), (26, 7.6, -6), '#2A2420')
    power = parts.button(body, 'power', (27, 7.02, -8), (29, 7.6, -6), '#2A2420')
    pad_l = intv_pad(body, 'pad_l', -28, 5, -19.5)
    pad_r = intv_pad(body, 'pad_r', 4, 5, -19.5)

    c = m.clip('focused', 5.0)
    c.slide(cart, 0.15, 1.7, (6, 0, 0), hold=0.5)
    c.pop(cart, 0.65, 0.7, (0, 3, 0), spin=(360, 0, 0))
    c.squash(body, 1.85, 0.08, 0.35)
    c.press(reset, 1.95, depth=0.4)
    c.tween(power, 'position', 2.1, 0.15, (0, 0, 1.5))
    c.tween(power, 'position', 4.75, 0.15, (0, 0, -1.5))
    c.slide(pad_r, 2.25, 2.3, (0, 8, 7), hold=1.1)
    # it tips only once it's lifted clear of the dock, and is level again before it drops back in
    c.swing(pad_r, 2.4, 2.0, (50, 0, 0), hold=1.1)
    c.wiggle(pad_r.disc, 2.85, 1.1, amp=(14, 0, 14), cycles=3)
    c.squash(pad_r, 4.55, 0.15, 0.35)
    c.wiggle(pad_l, 4.6, 0.35, amp=(0, 0, 4), cycles=2)
    c.wiggle(pad_l.disc, 4.6, 0.35, amp=(10, 0, 0), cycles=2)
    return m


@card('odyssey2')
def odyssey2(mid):
    m = Model(mid, 'Odyssey²', TABLE, note='the Magnavox Odyssey², its keyboard and cartridge slot, with its two '
              'joysticks; its focused clip types a run on the keyboard, pops the cartridge up in a spin and back, '
              'presses POWER with a bounce, then swings a joystick and hammers its red ACTION button while the other '
              'answers')
    silver, black, key = '#A8AAAE', '#1C1C21', '#C8C8CC'
    body = m.part('body', (0, 0, -15))
    body.box((-22, 0, -32), (22, 3, 2), black, name='plinth')
    keyrows = [R(3 + 4 * i, 8 + 3 * j, 3, 2, '#C84030' if (i, j) == (8, 1) else key) for i in range(9) for j in range(3)]
    deck = ([T(2, 1, 'ODYSSEY', '#2A2A30'), R(30, 1, 5, 5, '#D03028'), T(31, 1, '2', '#F4F4F4'), R(2, 7, 38, 13, black)]
            + keyrows + [R(3, 17, 7, 2, key), R(11, 17, 20, 2, key), R(32, 17, 7, 2, key)])
    body.box((-21, 3, -20), (21, 5, 1), silver, name='deck', top=deck)
    body.box((-21, 3, -31), (21, 9, -20), silver, name='back',
             top=[R(8, 2, 26, 6, '#121214'), H(8, 8, 26, 'base+1'), R(35, 3, 4, 5, '#2A2A30')])
    cart = body.part('cart', (0, 5, -26))
    cart.box((-9, 5, -27), (9, 11, -25), black, name='cart_shell',
             front=[LABEL(2, 0, 14, 4, bg='#E8E0C8', art=('#2A5AB0', '#F0D040', '#3A9A40'))],
             top=[VENTS(1, 'c', 16, 1, 'base+0.8', period=2, vertical=True)])
    power = parts.button(body, 'power', (15, 9.02, -27), (17, 9.8, -25), '#D83028', top=[H(0, 0, 2, 'base+1')])
    typed = []
    for k, (i, j) in enumerate(((1, 0), (4, 1), (6, 0), (2, 2), (7, 1))):
        x, z = -18 + 4 * i, -12 + 3 * j
        typed.append(parts.button(body, f'key{k}', (x, 5.02, z), (x + 3, 5.42, z + 2), key))
    joy1 = parts.joystick(m.turn, 'joy1', -17, 0, 12, base='#1E1E22', stick_colour='#141418', button='#D83028',
                          size=8, height=6)
    joy2 = parts.joystick(m.turn, 'joy2', -6, 0, 18, base='#1E1E22', stick_colour='#141418', button='#D83028',
                          size=8, height=6)

    c = m.clip('focused', 5.0)
    for k, kp in enumerate(typed):
        c.press(kp, 0.1 + 0.14 * k, depth=0.35, dur=0.12)
    c.pop(cart, 0.95, 1.0, (0, 13, 0), spin=(0, 360, 0))
    c.squash(body, 1.95, 0.1, 0.4)
    c.press(power, 2.2, depth=0.5)
    c.hop(body, 2.3, dur=0.5, height=1.5, squash=0.12)
    c.curve(joy1.stick, 'rotation', 2.6, 1.6, lambda u: (22 * math.sin(4 * math.pi * u) * math.sin(math.pi * u), 0,
                                                         22 * math.sin(2 * math.pi * u) * math.sin(math.pi * u)))
    c.presses(joy1.fire, (2.9, 3.3, 3.7), depth=0.4)
    c.wiggle(joy2.stick, 3.1, 0.9, amp=(0, 0, 20), cycles=2)
    c.press(joy2.fire, 3.5, depth=0.4)
    c.hop(body, 4.3, dur=0.55, height=2, squash=0.14)
    return m


def channelf_controller(parent, name, x0, z0):
    """A Channel F controller lying on the table: its ribbed grip along x and its knob (.knob, a part a clip can twist
    and plunge) at the right end."""
    part = parent.part(name, (x0 + 8, 0, z0 + 2))
    black = '#1A1A1E'
    ribs = [VENTS(1, 0, 13, 4, 'base-1.2', period=2, vertical=True)]
    part.box((x0, 0, z0), (x0 + 14, 4, z0 + 4), black, name=f'{name}_grip', top=ribs, front=ribs)
    part.box((x0 + 14, 1.4, z0 + 1.4), (x0 + 15.5, 2.6, z0 + 2.6), black, rim=False, name=f'{name}_neck')
    knob = part.part(f'{name}_knob', (x0 + 15.5, 2, z0 + 2))
    knob.box((x0 + 15.5, 0, z0), (x0 + 17, 4, z0 + 4), '#2A2A32', name=f'{name}_cap', right=[F(0, 0, 4, 4, 'base+1')])
    knob.box((x0 + 17, 1, z0 + 1), (x0 + 17.8, 3, z0 + 3), '#3A3A44', rim=False, name=f'{name}_dome',
             right=[P(0, 0, 'base+1.5')])
    part.knob = knob
    return part


@card('channelf')
def channelf(mid):
    m = Model(mid, 'Channel F', TABLE, note='the first Fairchild Channel F in walnut and black, its two controllers '
              'lying in front; its focused clip presses Press to Eject, springs the Videocart out with a roll and back '
              'into its slot, presses RESET and 1, then twists and plunges a controller\'s knob and hops it')
    walnut, black, chrome = '#6B3F24', '#1E1C1C', '#C8CCD2'
    body = m.part('body', (0, 0, -12))
    body.box((-20, 0, -28), (20, 2, 4), black, name='foot')
    body.box((-22, 2, -30), (22, 8, 6), walnut, name='base', front=[WOOD(0, 0, 44, 6, walnut)],
             left=[WOOD(0, 0, 36, 6, walnut)], right=[WOOD(0, 0, 36, 6, walnut)],
             top=[R(0, 0, 44, 36, black), H(4, 25, 20, '#8A7030'), R(26, 25, 13, 6, '#141416'), F(26, 25, 13, 6, '#D8D8D8')])
    body.box((-21, 8, -30), (21, 13, -8), black, name='lid',
             top=[R(1, 2, 40, 4, chrome), T(3, 2, 'FAIRCHILD', '#2A2A30', tiny=True), H(1, 6, 40, 'base+0.6')],
             front=[R(25, 1, 13, 3, '#0A0A0C')])
    cart = body.part('cart', (11, 10.5, -14))
    cart.box((6, 9.5, -22), (16, 11.5, -7), '#E8C040', name='cart_shell',
             top=[R(1, 8, 8, 6, '#F0E8D0'), R(1, 8, 8, 2, '#C03030')], front=[H(1, 0, 8, 'base+1')])
    reset = parts.button(body, 'reset', (-17, 8.02, -4), (-15, 8.6, -2), '#E89A30')
    one = parts.button(body, 'key1', (-14, 8.02, -4), (-12, 8.6, -2), '#D8B048')
    for k, x in enumerate((-11, -8, -5)):
        body.box((x, 8.02, -4), (x + 2, 8.6, -2), '#D8B048', name=f'key{k + 2}', rim=False)
    eject = parts.button(body, 'eject', (6, 8.02, 2), (15, 8.5, 4), '#3A3A40', top=[H(0, 0, 9, 'base+1.5')])
    ctrl1 = channelf_controller(m.turn, 'ctrl1', -21, 10)
    ctrl2 = channelf_controller(m.turn, 'ctrl2', -15, 16)

    c = m.clip('focused', 5.0)
    c.press(eject, 0.1, depth=0.35)
    c.slide(cart, 0.3, 2.2, (0, 0, 12), hold=0.8)
    c.pop(cart, 0.95, 0.85, (0, 6, 0), spin=(0, 0, 360))
    c.squash(body, 2.5, 0.08, 0.35)
    c.press(reset, 2.7, depth=0.4)
    c.press(one, 2.95, depth=0.4)
    c.curve(ctrl1.knob, 'rotation', 3.15, 1.1, lambda u: (45 * math.sin(4 * math.pi * u) * math.sin(math.pi * u), 0, 0))
    # plunged no further than its neck can take
    c.curve(ctrl1.knob, 'position', 3.15, 1.1,
            lambda u: (-0.8 * math.sin(6 * math.pi * u) * math.sin(math.pi * u), 0, 0))
    c.curve(ctrl2.knob, 'rotation', 3.5, 0.6, lambda u: (-30 * math.sin(2 * math.pi * u), 0, 0))
    c.wiggle(ctrl2, 3.5, 0.6, amp=(0, 6, 0), cycles=1.5)
    c.hop(ctrl1, 4.3, dur=0.6, height=3, squash=0.18, lean=(0, 0, -8))
    return m


@card('gx4000')
def gx4000(mid):
    m = Model(mid, 'GX4000', TABLE, note='Amstrad\'s GX4000 in its pale grey, the two rails with their round pads, the '
              'pink switch and its controller; its focused clip pops the cartridge out in a spin and drops it home, '
              'flicks the switch and lights the power light, presses PAUSE twice, plays on the D-pad, 1 and 2, and '
              'ends with a happy wobble')
    grey, ribs, pink = '#E2E0DA', '#B4B2AC', '#E0407A'
    body = m.part('body', (0, 0, -11))
    body.box((-22, 0, -26), (22, 4, 4), grey, name='base',
             front=[C(6, 2, 0.9, '#4A4A52'), R(15, 0, 14, 3, '#34343C'), H(16, 1, 6, '#F0F0F0'),
                    DIAG(24, 2, 3, '#E0304A'), DIAG(26, 2, 3, '#E0304A'),
                    P(34, 1, '#3A1414'), R(37, 1, 3, 2, '#4A4A52'), R(41, 1, 2, 2, '#4A4A52')])
    for side, x0 in (('l', -20), ('r', 12)):
        body.box((x0, 4, -26), (x0 + 8, 8, 2), grey, name=f'rail_{side}',
                 top=[VENTS(1, 2, 6, 13, ribs, period=2), C(4, 22.5, 3.3, 'base-0.6'), C(4, 22.5, 2.6, 'base+0.5')],
                 front=[C(4, 2, 2.4, 'base-0.3')])
    body.box((-8, 4, -22), (8, 6, -10), grey, name='slot_block', top=[R(1, 2, 14, 8, '#5A5A62'), R(2, 4, 12, 3, '#26262C')])
    cart = body.part('cart', (0, 2, -16.5))
    cart.box((-6, 2, -17.5), (6, 8, -15.5), '#6A6A72', name='cart_shell',
             front=[LABEL(1, 0, 10, 4, bg='#F0E8D8', art=('#6030A0', '#F0C030', '#30A0A0'))],
             top=[VENTS(1, 'c', 10, 1, 'base-1', period=2, vertical=True)])
    switch = parts.button(body, 'switch', (15, 8.02, -9), (17, 9.4, -5), pink, top=[H(0, 0, 2, 'base+1')])
    lamp = parts.light(body, 'power_lamp', (12, 2, 0), (13, 3, 4), '#FF3A2A')
    pause = body.part('pause', (-16, 8, -3.5))
    round_slab(pause, 'pause', -16, 8.02, -3.5, 2.4, 0.5, '#CFCDC7', top=[C(1.5, 1.5, 1, 'base+0.8')])

    pad = m.part('pad', (-19, 0, 14))
    pad.box((-27, 0, 10), (-11, 2, 18), grey, name='pad_body', top=[R(7, 6, 4, 1, '#C02848')])
    pad.box((-22, 2, 10), (-16, 3, 13), grey, name='pad_hump', top=[H(1, 0, 4, 'base+1')])
    dpad = parts.cross(pad, 'dpad', -23.5, 2.02, 14.5, size=5, h=0.5, colour='#8A8A92')
    b1 = parts.button(pad, 'b1', (-16, 2.02, 14), (-14, 2.6, 16), pink, top=[BTN(0, 0, 'base', 2)])
    b2 = parts.button(pad, 'b2', (-13.5, 2.02, 14), (-11.5, 2.6, 16), pink, top=[BTN(0, 0, 'base', 2)])

    c = m.clip('focused', 4.8)
    c.pop(cart, 0.1, 1.0, (0, 12, 0), spin=(0, 360, 0))
    c.squash(body, 1.1, 0.1, 0.4)
    c.tween(switch, 'position', 1.35, 0.15, (0, 0, 3))
    c.tween(switch, 'position', 4.5, 0.15, (0, 0, -3))
    c.show(lamp, [(1.45, 4.6)], lamp.out)
    c.presses(pause, (1.75, 2.05), depth=0.4)
    c.wiggle(dpad, 2.3, 1.2, amp=(12, 0, 12), cycles=3)
    c.presses(b1, (2.4, 2.9, 3.4), depth=0.4)
    c.presses(b2, (2.65, 3.15), depth=0.4)
    c.hop(pad, 3.6, dur=0.5, height=2.5, squash=0.15)
    c.wiggle(body, 3.9, 0.8, amp=(0, 0, 5), cycles=2)
    return m
