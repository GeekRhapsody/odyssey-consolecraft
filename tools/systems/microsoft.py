"""Microsoft's Xboxes."""
import math

from craft import TABLE, BTN, C, DOTS, F, H, P, R, T, VENTS, Model, parts, shade
from systems import card

ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')


def x_top(arm=3.2):
    """The first Xbox's top: the X's ridges running from the corners to the middle, lighter than the slopes between
    them, and the fins of the vents in the side slopes."""
    def paint(cv):
        w, h = cv.w, cv.h
        for y in range(h):
            for x in range(w):
                u, v = (x + 0.5) / w, (y + 0.5) / h
                d = min(abs(v - u) * w, abs(v + u - 1) * w)
                if d < arm:
                    cv.put(x, y, shade(cv.base, 0.9 if d < arm - 1 else 0.4))
                elif min(u, 1 - u) < min(v, 1 - v) and y % 2 == 0:
                    cv.put(x, y, shade(cv.base, -1.2))
    return paint


def disc(parent, name, cx, y, cz, r, label):
    """A DVD lying flat, round the blocky way, with a made-up game's label."""
    return parts.disc(parent, name, cx, y, cz, r=r, colour='#C9CDD6', label=label)


@card('xbox')
def xbox(mid):
    m = Model(mid, 'Xbox', TABLE, note='the original Xbox in black, the X on its top round the green jewel, and its '
              'Controller S; its focused clip lights the power ring and the jewel, slides the tray out and flips a DVD '
              'over in the air, then stamps the heavy console down and plays on the pad')
    black, port = '#1B1C1F', '#0A0A0C'
    # the whole console tips on its back edge for its stamp, so it has a part of its own for that
    chassis = m.part('chassis', (0, 0, -20))
    body = chassis.part('body', (0, 0, -1))
    ribs = [VENTS(0, 1, 38, 12, 'base-1.4', period=2)]
    body.box((-24, 0, -20), (24, 14, 18), black, name='shell', top=[x_top()], left=ribs, right=ribs,
             front=[R(4, 9, 5, 2, port), F(3, 8, 7, 4, 'base+1'), R(12, 9, 5, 2, port), F(11, 8, 7, 4, 'base+1'),
                    R(31, 9, 5, 2, port), F(30, 8, 7, 4, 'base+1'), R(39, 9, 5, 2, port), F(38, 8, 7, 4, 'base+1')])
    for i, (w, d, lift) in enumerate(((11, 4, 0.0), (4, 11, 0.01), (8, 8, 0.02))):
        top = [C(4, 4, 3.6, '#2E8A22'), T('c', 'c', 'X', '#123A0E')] if i == 2 else []
        body.box((-w / 2, 14 + lift, -1 - d / 2), (w / 2, 15 + lift, -1 + d / 2), '#3C9A2E', rim=False, name=f'jewel{i}',
                 top=top, flat=('front', 'back', 'left', 'right', 'bottom'))
    body.box((-4, 1, 18), (4, 13, 19.5), '#202125', name='centre', front=[H(1, 6, 6, 'base-1')])
    eject = parts.button(body, 'eject', (-1.5, 8.5, 19.52), (1.5, 11.5, 20.1), '#2C2D33', front=[BTN(0, 0, 'base', 3)])
    power = parts.button(body, 'power', (-1.5, 3, 19.52), (1.5, 6, 20.1), '#2C2D33', front=[BTN(0, 0, 'base', 3)])
    ring = parts.light(body, 'power_ring', (-2, 2.5, 19.5), (2, 6.5, 19.5), '#5CFF5A')
    glow = parts.light(body, 'jewel_glow', (-2.5, 15, -3.5), (2.5, 15, 1.5), '#B4FF7A', face='top')
    tray = body.part('tray', (-13.5, 8, 18))
    tray.box((-22, 7, 18), (-5, 13, 18.06), '#141417', name='tray_front', front=[T(1, 0, 'XBOX', '#C8CCD4')])
    tray.box((-21, 8, -8), (-6, 9, 17.9), '#202124', name='tray_bed', top=[R('c', 'c', 13, 13, '#141417')])
    dvd = disc(tray, 'dvd', -13.5, 9, 6, 6, ('#2E7A2A', '#F0F0E8'))

    # the Controller S, at the console's front right
    pad = m.part('pad', (15, 0, 27))
    pad.box((5, 0, 22), (25, 3.4, 29), '#202125', name='pad_body', top=[C(10, 1.5, 1.6, '#3C9A2E'), P(10, 1, '#123A0E'),
                                                                       P(13, 5, '#D8D8DC'), P(14, 5, '#101012')])
    pad.box((5, 0, 29), (11, 3, 34), '#202125', name='grip_l')
    pad.box((19, 0, 29), (25, 3, 34), '#202125', name='grip_r')
    stick_l = parts.stick(pad, 'stick_l', 8.5, 3.4, 24, w=2.4)
    stick_r = parts.stick(pad, 'stick_r', 18, 3.4, 27.2, w=2.4)
    dpad = parts.cross(pad, 'dpad', 11.5, 3.4, 27.2, size=3, h=0.4, colour='#34353C')
    face = {}
    for key, (x, z), col in (('y', (22, 23.2), '#F2C230'), ('b', (23.3, 24.5), '#D0342C'), ('a', (22, 25.8), '#3AA64A'),
                             ('x', (20.7, 24.5), '#2F5FD0')):
        face[key] = parts.button(pad, f'btn_{key}', (x - 0.55, 3.4, z - 0.55), (x + 0.55, 3.9, z + 0.55), col)

    c = m.clip('focused', 5.4)
    c.press(power, 0.05, depth=0.4, axis=(0, 0, -1))
    c.show(ring, [(0.15, 5.2)], ring.out)
    c.show(glow, [(0.3, 0.55), (0.75, 5.2)], glow.out)
    c.press(eject, 0.7, depth=0.4, axis=(0, 0, -1))
    c.slide(tray, 0.85, 2.1, (0, 0, 14), hold=1.0)
    c.pop(dvd, 1.35, 0.95, (0, 14, 0), spin=(0, 0, 360))

    def stamp(u):
        lift = math.sin(0.5 * math.pi * u / 0.7) if u < 0.7 else (1 - ((u - 0.7) / 0.15) ** 2 if u < 0.85 else 0)
        return (-6 * lift, 0, 0)
    c.curve(chassis, 'rotation', 3.0, 0.8, stamp)
    c.squash(body, 3.68, 0.12, 0.4)
    c.shake(pad, 3.7, 0.35, amp=(0, 0.5, 0))
    c.curve(stick_l, 'rotation', 3.9, 1.0, lambda u: (18 * math.sin(math.pi * u) * math.sin(4 * math.pi * u), 0,
                                                       18 * math.sin(math.pi * u) * math.cos(4 * math.pi * u)))
    c.wiggle(stick_r, 4.0, 0.9, amp=(0, 0, 18), cycles=2)
    for k, key in enumerate(('a', 'b', 'x', 'y')):
        c.press(face[key], 4.0 + 0.18 * k, depth=0.35)
    c.presses(dpad, (4.1, 4.4), depth=0.35)
    c.hop(pad, 4.8, dur=0.5, height=2.5, squash=0.14, lean=(0, 0, -8))
    return m


@card('xbox360')
def xbox360(mid):
    m = Model(mid, 'Xbox 360', TABLE, note='the first Xbox 360 in white, lying flat with its hard drive on its left end '
              'and its controller on its top; its focused clip presses the Guide button and lights the Ring of Light a '
              'quadrant at a time, slides the tray out and spins a disc up and back, and hops the controller off the '
              'top and back')
    white, grey = '#ECEDEF', '#A9ADB5'
    body = m.part('body', (0, 0, 0))
    grille = [R(0, 0, 42, 14, grey), DOTS(1, 1, 40, 12, '#6E727A', period=2)]
    body.box((-25, 0, -21), (-19, 14, 21), white, name='end_l', left=grille)
    body.box((19, 0, -21), (25, 14, 21), white, name='end_r', right=grille,
             front=[C(3, 7, 2.9, '#C4C8D0'), C(3, 7, 2.2, '#DCDEE2')])
    body.box((-19, 1, -21), (19, 13, 21), white, name='middle', top=[T('c', 4, 'XBOX 360', 'base-0.7')],
             front=[R(3, 7, 4, 2, '#D6D8DC'), F(3, 7, 4, 2, '#B8BCC4'), R(8, 7, 4, 2, '#D6D8DC'), F(8, 7, 4, 2, '#B8BCC4'),
                    H(24, 3, 2, '#9EA2AA'), P(34, 10, '#B8BCC4'), P(36, 10, '#B8BCC4')])
    body.box((-27, 1, -17), (-25, 13, 15), '#9EA2AA', name='hdd', left=[R(7, 4, 18, 4, '#D8DADE'), H(7, 4, 18, '#F0F0F2')])
    power = parts.button(body, 'power', (20.5, 5.5, 21.02), (23.5, 8.5, 21.6), '#E4E5E8', front=[BTN(0, 0, 'base', 3)])
    ring = []
    for k, (frm, to) in enumerate((((21, 9, 21), (23, 10, 21)), ((23.7, 6, 21), (24.7, 8, 21)),
                                   ((21, 4, 21), (23, 5, 21)), ((19.3, 6, 21), (20.3, 8, 21)))):
        ring.append(parts.light(body, f'ring{k}', frm, to, '#5CFF4A'))
    tray = body.part('tray', (-6, 8, 21))
    tray.box((-16, 8, 21), (4, 11, 21.06), '#2A2B30', name='tray_front', front=[H(1, 1, 18, '#B8BCC4')])
    tray.box((-15, 8.5, -4), (3, 9.5, 20.9), '#DADCE0', name='tray_bed', top=[R('c', 'c', 15, 15, '#C4C6CC')])
    dvd = disc(tray, 'dvd', -6, 9.5, 9, 6.5, ('#D05A20', '#F4ECD8'))

    # the controller, lying on the console's top, a shade greyer than it so the two don't run together
    pad = body.part('pad', (0, 13, 1))
    shell = '#D9DBE1'
    pad.box((-11, 13.02, -4), (11, 15.5, 4), shell, name='pad_body', top=[H(9, 1, 4, '#C8CAD0'), P(8, 5, '#D8D8DC'), P(13, 5, '#D8D8DC')])
    pad.box((-11, 13.02, 4), (-5, 15.2, 10), shell, name='grip_l', top=[H(0, -1, 6, '#9EA2AA')])
    pad.box((5, 13.02, 4), (11, 15.2, 10), shell, name='grip_r', top=[H(0, -1, 6, '#9EA2AA')])
    stick_l = parts.stick(pad, 'stick_l', -6.5, 15.5, -1, colour='#60646C', cap='#80848C', w=2.6)
    stick_r = parts.stick(pad, 'stick_r', 3, 15.5, 2, colour='#60646C', cap='#80848C', w=2.6)
    dpad = parts.cross(pad, 'dpad', -3, 15.5, 2, size=3, h=0.4, colour='#8A8E96')
    guide = parts.button(pad, 'guide', (-1, 15.5, -3.4), (1, 16, -1.4), '#C8CCD4', top=[P(0, 0, '#3AA64A'), P(1, 1, '#3AA64A')])
    face = {}
    for key, (x, z), col in (('y', (6.5, -2.3), '#F2C230'), ('b', (7.8, -1), '#D0342C'), ('a', (6.5, 0.3), '#3AA64A'),
                             ('x', (5.2, -1), '#2F5FD0')):
        face[key] = parts.button(pad, f'btn_{key}', (x - 0.55, 15.5, z - 0.55), (x + 0.55, 16, z + 0.55), col)

    c = m.clip('focused', 5.4)
    c.press(guide, 0.05, depth=0.35)
    c.press(power, 0.1, depth=0.4, axis=(0, 0, -1))
    for k, lamp in enumerate(ring):
        c.show(lamp, [(0.25 + 0.15 * k, 4.5), (4.65, 5.2)], lamp.out)
    c.slide(tray, 1.0, 2.0, (0, 0, 12), hold=0.9)
    c.pop(dvd, 1.45, 0.9, (0, 12, 0), spin=(0, 720, 0))
    c.squash(body, 3.0, 0.06, 0.3)
    c.hop(pad, 3.05, dur=0.8, height=7, squash=0.2, spin=(0, 360, 0))
    c.squash(body, 3.85, 0.08, 0.35)
    c.wiggle(stick_l, 4.0, 0.9, amp=(16, 0, 16), cycles=2)
    c.wiggle(stick_r, 4.1, 0.8, amp=(0, 0, 18), cycles=2)
    for k, key in enumerate(('a', 'x', 'y', 'b')):
        c.press(face[key], 4.0 + 0.15 * k, depth=0.35)
    c.presses(dpad, (4.3, 4.6), depth=0.3)
    return m
