"""Sony's PlayStations."""
import math

from craft import TABLE, UPRIGHT, EMBLEM, DESK, BTN, C, DOTS, FILL, LED, P, R, SCREEN, T, V, VENTS, H, Model, parts
from systems import card

ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')


def disc(parent, name, cx, y, cz, r, colour, label, under, pivot=None, upright=False):
    """A disc, round the blocky way (a cross of three boxes) as parts.disc makes it, its underside painted under (a
    PlayStation disc's black, a Blu-ray's blue). Lying flat on y, or (upright) standing on its edge at height y with
    its label facing +x, as a disc stands in a PS5's drive."""
    part = parent.part(name, pivot or (cx, y, cz))
    a, b, c = round(r * 2), round(r * 2 * 0.72), round(r * 2 * 0.4)
    for i, (w, d, lift) in enumerate(((a, c, 0.0), (c, a, 0.01), (b, b, 0.02))):
        if i == 2:
            label_ops = [C(b / 2, b / 2, b / 2 - 0.6, label[0]), R(0, b // 2 - 1, b, 2, label[1]),
                         C(b / 2, b / 2, max(1.2, b / 6), colour), C(b / 2, b / 2, 0.8, '#202028'), H(1, 1, 2, '#FFFFFF')]
        else:
            label_ops = [H(1, 0, max(1, w - 2), 'base+1.5'), R(0, 1, w, max(1, d - 2), 'base')]
        if upright:
            part.box((cx + lift, y - d / 2, cz - w / 2), (cx + 0.6 + lift, y + d / 2, cz + w / 2), colour, rim=False,
                     name=f'{name}_{i}', right=label_ops, left=[FILL(under)], flat=('front', 'back', 'top', 'bottom'))
        else:
            part.box((cx - w / 2, y + lift, cz - d / 2), (cx + w / 2, y + 0.6 + lift, cz + d / 2), colour, rim=False,
                     name=f'{name}_{i}', top=label_ops, bottom=[FILL(under)], flat=('front', 'back', 'left', 'right'))
    return part


def face_stick(parent, name, cx, cy, z, w=2.6, colour='#1C1C22', cap='#2E2E36'):
    """An analogue stick on a handheld's face (facing +z): a post and a wider cap, a part a clip can tip."""
    part = parent.part(name, (cx, cy, z))
    part.box((cx - w / 4, cy - w / 4, z), (cx + w / 4, cy + w / 4, z + 0.5), colour, rim=False, name=f'{name}_post')
    part.box((cx - w / 2, cy - w / 2, z + 0.5), (cx + w / 2, cy + w / 2, z + 1.1), cap, rim=False, name=f'{name}_cap',
             front=[R(0, 0, 1, 1, 'base+1.5')])
    return part


def rounded_ends(part, x_in, steps, z0, z1, colour, name, front=None):
    """A handheld's rounded ends as steps: for each (width, y0, y1) a box going out from x_in on both sides, the
    narrower ones further out. front(side, k, w, h) gives a step's front paint."""
    for side in (-1, 1):
        x = x_in
        for k, (w, y0, y1) in enumerate(steps):
            x0, x1 = sorted((side * x, side * (x + w)))
            ops = front(side, k, w, y1 - y0) if front else []
            part.box((x0, y0, z0), (x1, y1, z1), colour, name=f'{name}{"lr"[side > 0]}{k}', front=ops)
            x += w


@card('psx')
def psx(mid):
    m = Model(mid, 'PlayStation', TABLE, note='the grey SCPH-1002 and its pad; its focused clip presses OPEN, springs '
              'the lid up and flips a black disc out of the well and back, slams the lid shut, lights POWER and plays '
              'on the pad')
    grey, pale = '#B8B7B4', '#C4C3C0'
    body = m.part('body', (0, 0, -10))
    fins = [VENTS(1, 1, 32, 6, 'base-1', period=2, vertical=True)]
    body.box((-25, 0, -27), (25, 8, 7), grey, name='base', top=[C(25, 17, 12.4, 'base-1.4')],
             front=[R(15, 4, 8, 2, '#4A4A52'), R(16, 1, 6, 1, '#303036'), R(27, 4, 8, 2, '#4A4A52'),
                    R(28, 1, 6, 1, '#303036')],
             left=fins, right=fins)
    pod_fins = [VENTS(1, 0, 32, 2, 'base-1', period=2, vertical=True)]
    body.box((-25, 8, -27), (-12, 11, 7), grey, name='pod_l', left=pod_fins,
             top=[C(6.5, 26.5, 3.4, 'base-1'), C(6.5, 18.5, 2.3, 'base-1'), P(10, 26, '#2E4A30')])
    body.box((12, 8, -27), (25, 11, 7), grey, name='pod_r', right=pod_fins, top=[C(6.5, 26.5, 3.4, 'base-1')])
    # the round lid, as a cross of three boxes; its middle square is the highest, so its print covers the arms. It's
    # hinged along its top's back edge: opened this wide about its bottom edge, its back would swing down into the base
    lid = body.part('lid', (0, 10, -21.5))
    for i, (w, d, lift) in enumerate(((23, 9, 0.0), (9, 23, 0.01), (17, 17, 0.02))):
        top = ([T('c', 2, 'SONY', '#56565F'), P(7, 11, '#D0342C'), P(8, 11, '#F2C230'), P(7, 12, '#3AA64A'),
                P(8, 12, '#2F5FD0')] if i == 2 else [H(1, 0, w - 2, 'base+0.8')])
        lid.box((-w / 2, 8.02 + lift, -10 - d / 2), (w / 2, 10 + lift, -10 + d / 2), pale, rim=False,
                name=f'lid_{i}', top=top, flat=('front', 'back', 'left', 'right'))
    cd = disc(body, 'disc', 0, 6.8, -10, 9.5, '#C8CCD6', ('#ECEAE2', '#3050B0'), '#121216')
    power = parts.button(body, 'power', (-21, 11.02, -3), (-16, 11.6, 2), pale, top=[BTN(0, 0, 'base', 5)])
    reset = parts.button(body, 'reset', (-20, 11.02, -10), (-17, 11.5, -7), pale, top=[BTN(0, 0, 'base', 3)])
    eject = parts.button(body, 'open', (16, 11.02, -3), (21, 11.6, 2), pale, top=[BTN(0, 0, 'base', 5)])
    lamp = parts.light(body, 'power_lamp', (-15, 11, -1), (-14, 11, 0), '#46FF6A', face='top')

    # the first pad, the digital SCPH-1080, its cable end towards the console, far enough away for its spin in the hop
    pad = m.part('pad', (-12, 0, 22))
    pad.box((-25, 0, 15), (1, 3, 22), grey, name='pad_body',
            top=[H(10, 1, 6, 'base-0.8'), R(10, 4, 2, 1, '#5A5A62'), R(14, 4, 2, 1, '#5A5A62')])
    pad.box((-25, 0, 22), (-17, 2.6, 29), grey, name='grip_l')
    pad.box((-7, 0, 22), (1, 2.6, 29), grey, name='grip_r')
    pad.box((-24, 1, 14.3), (-19, 2.6, 15), '#8E8D8A', name='l1', rim=False)
    pad.box((-5, 1, 14.3), (0, 2.6, 15), '#8E8D8A', name='r1', rim=False)
    dpad = parts.cross(pad, 'dpad', -21, 3, 18.5, size=5, h=0.5, colour='#5E5E66')
    face = {}
    for key, (x, z), col in (('triangle', (-3, 16.5), '#3AB06A'), ('circle', (-1, 18.5), '#E0405A'),
                             ('cross', (-3, 20.5), '#5A82E0'), ('square', (-5, 18.5), '#E070C0')):
        face[key] = parts.button(pad, key, (x - 0.75, 3, z - 0.75), (x + 0.75, 3.5, z + 0.75), col)

    c = m.clip('focused', 5.0)
    c.press(eject, 0.1, depth=0.5)
    c.swing(lid, 0.25, 2.0, (-105, 0, 0), hold=0.9)
    c.pop(cd, 0.7, 1.0, (0, 17, 0), spin=(360, 0, 0))
    c.squash(body, 2.25, 0.12, 0.42)
    c.press(reset, 2.45, depth=0.4)
    c.press(power, 2.6, depth=0.5)
    c.show(lamp, [(2.7, 4.85)], lamp.out)
    c.wiggle(dpad, 2.9, 1.0, amp=(10, 0, 10), cycles=2)
    c.presses(dpad, (2.95, 3.25), depth=0.4)
    for k, key in enumerate(('triangle', 'circle', 'cross', 'square')):
        c.press(face[key], 3.05 + 0.2 * k, depth=0.4)
    c.wiggle(pad, 3.0, 1.1, amp=(0, 7, 0), cycles=2)
    c.hop(pad, 4.1, dur=0.65, height=4, squash=0.18, spin=(0, 360, 0))
    c.hop(body, 4.2, dur=0.5, height=1.5, squash=0.1)
    return m


@card('ps2')
def ps2(mid):
    m = Model(mid, 'PlayStation 2', TABLE, note='the black launch model lying flat, its DualShock 2 in front; its '
              'focused clip slides the tray out, flips a DVD up in a spin and back, shuts it and lights the console, '
              'then plays on the pad')
    black, deck = '#26272E', '#2C2D35'
    body = m.part('body', (0, 0, -8))
    body.box((-27, 0, -24), (27, 6, 8), black, name='lower',
             front=[R(3, 1, 6, 1, '#08080A'), R(11, 1, 6, 1, '#08080A'), R(4, 3, 4, 2, '#0A0A0C'), R(12, 3, 4, 2, '#0A0A0C')],
             left=[VENTS(2, 2, 28, 3, 'base-1.2', period=2, vertical=True)],
             right=[VENTS(2, 2, 28, 3, 'base-1.2', period=2, vertical=True)])
    # the deep groove between the two halves, as the PS2 has all round
    body.box((-26, 6, -23), (26, 7, 6), '#0A0A0C', name='groove', flat=ALL)
    body.box((-27, 7, -24), (27, 14, 7), deck, name='upper',
             front=[R(12, 0, 30, 6, '#0A0A0C'), BTN(45, 1, '#33343C', 2), LED(48, 1, '#1A2A1A'), BTN(45, 4, '#33343C', 2),
                    LED(48, 4, '#1A1A2E')],
             top=[T(3, 24, 'PS2', '#2F62D8'), VENTS(34, 2, 18, 27, 'base-0.5', period=3, vertical=True)])
    tray = body.part('tray', (0, 8, 0))
    tray.box((-14, 7.6, 6.4), (14, 12.4, 7.05), '#26272E', name='tray_front', front=[H(1, 2, 26, 'base-1')])
    tray.box((-13, 8.4, -16), (13, 9.4, 6.4), '#2A2B33', name='tray_bed', top=[R('c', 'c', 14, 14, '#1E1F25')])
    disc = parts.disc(tray, 'disc', 0, 9.4, -4.5, r=6, colour='#B8C2E0', label=('#22306E', '#E8ECF8'))
    power = parts.light(body, 'power_lamp', (21, 12, 0), (22, 13, 7), '#3CFF5A')
    eject = parts.light(body, 'eject_lamp', (21, 9, 0), (22, 10, 7), '#3A8CFF')

    pad = m.part('pad', (-13, 0, 19))
    pad.box((-26, 0, 13), (0, 3, 20), '#1E1F25', name='pad_body',
            top=[BTN(19, 2, '#3AB06A', 1), BTN(21, 1, '#E0405A', 1),
                 BTN(21, 4, '#4A78E0', 1), BTN(19, 5, '#E070C0', 1), R(12, 5, 2, 1, '#C02020')])
    pad.box((-26, 0, 20), (-19, 2.6, 27), '#1E1F25', name='grip_l')
    pad.box((-7, 0, 20), (0, 2.6, 27), '#1E1F25', name='grip_r')
    pad.box((-25, 3, 13), (-20, 3.6, 14), '#2A2B32', name='l1', rim=False)
    pad.box((-6, 3, 13), (-1, 3.6, 14), '#2A2B32', name='r1', rim=False)
    dpad = parts.cross(pad, 'dpad', -21.5, 3, 16.5, size=5, h=0.5, colour='#2C2D35')
    stick_l = parts.stick(pad, 'stick_l', -16, 3, 18.5, w=2.6)
    stick_r = parts.stick(pad, 'stick_r', -10, 3, 18.5, w=2.6)

    c = m.clip('focused', 4.6)
    c.hop(pad, 0.0, dur=0.5, height=3, squash=0.2)
    c.show(eject, [(0.4, 0.95)], eject.out)
    c.slide(tray, 0.45, 2.0, (0, 0, 13), hold=1.1)
    c.pop(disc, 1.0, 0.95, (0, 15, 1), spin=(0, 360, 0))
    c.show(power, [(2.5, 4.45)], power.out)
    c.squash(body, 2.45, 0.1, 0.4)
    c.curve(stick_l, 'rotation', 2.7, 1.4, lambda u: (16 * math.sin(math.pi * u) * math.sin(4 * math.pi * u), 0,
                                                       16 * math.sin(math.pi * u) * math.cos(4 * math.pi * u)))
    c.wiggle(stick_r, 2.9, 1.2, amp=(18, 0, 0), cycles=3)
    c.presses(dpad, (2.8, 3.2, 3.6), depth=0.4)
    c.wiggle(pad, 3.0, 1.2, amp=(0, 6, 0), cycles=2)
    c.hop(pad, 4.05, dur=0.45, height=2, squash=0.12)
    return m


@card('ps3')
def ps3(mid):
    m = Model(mid, 'PlayStation 3', TABLE, note="the original fat PS3 in piano black, its chrome-edged front and the "
              "drive's silver face; its focused clip ejects a Blu-ray, flips it in the air and lets the drive gulp it "
              "back, turns the power light green and sweeps a shine across its glossy top")
    black, silver = '#1C1D23', '#B4BAC4'
    body = m.part('body', (0, 0, -10))
    body.box((-26, 0, -30), (26, 2, 7), '#0E0E12', name='base', front=[VENTS(1, 0, 50, 2, 'base+1', period=2, vertical=True)])
    body.box((-27, 2, -32), (27, 9, 10), black, name='shell',
             front=[H(0, 0, 54, '#C9CED8'), R(29, 1, 23, 5, silver), H(31, 2, 19, '#08080A'), H(30, 1, 21, 'base+5'),
                    P(40, 4, '#D0342C'), P(41, 4, '#2F5FD0'), P(51, 5, '#5A1010')],
             right=[DOTS(2, 1, 38, 5, '#07070A', period=2)], left=[H(0, 0, 42, 'base+3')])
    body.box((-25, 3, 10), (-1, 8, 10.8), black, name='flap', front=[H(1, 0, 22, 'base+2'), H(1, 4, 22, 'base-0.5')])
    # the curved top: two slabs tipped to meet at the peak, thick enough to bury their undersides in the shell
    body.box((-26.7, 2.5, -12.8), (26.7, 9, 10), '#141519', name='roof_front', rot=(15.3, 0, 0), origin=(0, 9, 10),
             top=[T('c', 6, 'PLAYSTATION 3', '#7E838D'), H(0, 22, 53, '#C9CED8')], flat=('left', 'right', 'front', 'back', 'bottom'))
    body.box((-26.7, 5, -32), (26.7, 11.5, -11.7), '#141519', name='roof_back', rot=(-9.9, 0, 0), origin=(0, 11.5, -32),
             flat=('left', 'right', 'front', 'back', 'bottom'))
    bluray = disc(body, 'disc', 13, 6.2, 2, 7, '#C8CCD8', ('#203C8C', '#E8E8F0'), '#8E96D0')
    lamp = parts.light(body, 'power_lamp', (24, 3, 10), (25, 4, 10), '#46FF6A')
    # a shine that sweeps over the glossy top: buried in the front slab at rest, lifted out while it runs
    glint = body.part('glint', (0, 9, 0))
    run = glint.part('glint_run', (-24, 9, 0))
    run.box((-24.5, 8.6, -11), (-23.5, 8.9, 9), '#F4F6FF', rim=False, rot=(15.3, 0, 0), origin=(0, 9, 10), flat=ALL)

    c = m.clip('focused', 4.6)
    c.curve(body, 'scale', 0.0, 0.4, lambda u: (-0.03 * math.sin(math.pi * u), 0.06 * math.sin(math.pi * u), -0.03 * math.sin(math.pi * u)))
    c.tween(bluray, 'position', 0.35, 0.35, (0, 0, 15), ease='out')
    c.pop(bluray, 0.75, 1.05, (0, 13, 3), spin=(360, 0, 0))
    c.tween(bluray, 'position', 1.85, 0.4, (0, 0, -15), ease='in')
    c.squash(body, 2.25, 0.13, 0.45)
    c.show(lamp, [(2.35, 4.5)], lamp.out)
    c.show(glint, [(2.7, 3.4)], (0, 0.45, 0))
    c.tween(run, 'position', 2.7, 0.7, (48, 0, 0))
    c.tween(run, 'position', 3.5, 0.3, (-48, 0, 0))
    c.hop(body, 3.6, dur=0.6, height=2.5, squash=0.12)
    return m


def dualshock4(m, name, cx, cz, lamp_colour):
    """The DualShock 4 lying on the table, its light bar along its back edge: returns its part and its moving bits."""
    black = '#1E1F24'
    pad = m.part(name, (cx, 0, cz))
    pad.box((cx - 9, 0, cz - 3.5), (cx + 9, 3, cz + 3.5), black, name=f'{name}_body',
            top=[P(9, 6, '#3A3B42'), P(8, 6, '#2A2B30')])
    pad.box((cx - 9, 0, cz + 3.5), (cx - 4, 2.6, cz + 9.5), black, name=f'{name}_grip_l')
    pad.box((cx + 4, 0, cz + 3.5), (cx + 9, 2.6, cz + 9.5), black, name=f'{name}_grip_r')
    bits = {'pad': pad}
    bits['touch'] = parts.button(pad, f'{name}_touch', (cx - 3, 3, cz - 2.5), (cx + 3, 3.35, cz + 0.5), '#2C2D33')
    bits['lamp'] = parts.light(pad, f'{name}_light', (cx - 8, 3, cz - 3.4), (cx + 8, 3, cz - 2.5), lamp_colour, face='top')
    bits['dpad'] = parts.cross(pad, f'{name}_dpad', cx - 6.5, 3, cz - 0.5, size=4, h=0.45, colour='#2E2F36')
    bits['stick_l'] = parts.stick(pad, f'{name}_stick_l', cx - 3, 3, cz + 2, w=2.4)
    bits['stick_r'] = parts.stick(pad, f'{name}_stick_r', cx + 3, 3, cz + 2, w=2.4)
    for key, (dx, dz), col in (('triangle', (6.5, -2.2), '#3AB06A'), ('circle', (8.2, -0.5), '#E0405A'),
                               ('cross', (6.5, 1.2), '#5A82E0'), ('square', (4.8, -0.5), '#E070C0')):
        bits[key] = parts.button(pad, f'{name}_{key}', (cx + dx - 0.6, 3, cz + dz - 0.6), (cx + dx + 0.6, 3.45, cz + dz + 0.6), col)
    return bits


@card('ps4')
def ps4(mid):
    m = Model(mid, 'PlayStation 4', TABLE, note="the first PS4, its glossy and matte deck over the slit, and its "
              "DualShock 4; its focused clip wakes it from the pad's PS button, pulses its light bar blue and then "
              "white, spits the disc half out of the slit and gulps it back, then steers the pad round a bend")
    matte, gloss = '#2A2B31', '#141519'
    body = m.part('body', (2, 0, -7))
    body.box((-16, 0, -27), (20, 3, 11), '#1A1B20', name='lower', front=[VENTS(1, 1, 34, 1, 'base-1.5', period=2, vertical=True)],
             right=[VENTS(1, 1, 36, 1, 'base-1.5', period=2, vertical=True)])
    body.box((-15, 3, -26), (19, 4, 10), '#08080A', name='slit', flat=ALL)
    body.box((-17, 4, -28), (21, 9, 14), matte, name='deck',
             top=[R(0, 0, 13, 42, gloss), V(13, 0, 42, '#060608'), P(10, 2, '#5A5C66'), P(11, 2, '#5A5C66')],
             front=[R(0, 0, 13, 5, gloss), V(13, 0, 5, '#060608'), T(25, 0, 'PS4', 'base+1.6')],
             right=[H(0, 4, 42, 'base-1')])
    # the light bar in the groove, short of the deck's ends; its white light sits a hair inside its blue one
    lamp_blue = parts.light(body, 'bar_blue', (-4, 9, -27.9), (-3, 9, 13.9), '#3A7CFF', face='top')
    lamp_white = parts.light(body, 'bar_white', (-3.95, 8.99, -27.8), (-3.05, 8.99, 13.8), '#F2F6FF', face='top')
    blu = disc(body, 'disc', 4, 3.2, -1, 6, '#C8CCD8', ('#C04020', '#F0E8D0'), '#8E96D0')
    pad = dualshock4(m, 'pad', -19, 22, '#3A7CFF')

    c = m.clip('focused', 4.8)
    c.press(pad['touch'], 0.05, depth=0.25)
    c.show(pad['lamp'], [(0.2, 4.6)], pad['lamp'].out)
    c.show(lamp_blue, [(0.3, 0.55), (0.75, 1.0), (1.2, 1.45)], lamp_blue.out)
    c.show(lamp_white, [(1.6, 4.6)], lamp_white.out)
    c.squash(body, 0.3, 0.06, 0.35)
    c.tween(blu, 'position', 1.7, 0.3, (0, 0, 16), ease='out_back')
    c.tween(blu, 'position', 2.25, 0.3, (0, 0, -16), ease='in_back')
    c.squash(body, 2.55, 0.12, 0.42)
    c.path(pad['pad'], 2.7, 1.7, [(0, 4, 0), (0, 4, 0), (0, 4, 0)])
    c.curve(pad['pad'], 'rotation', 2.85, 1.4, lambda u: (-8 * math.sin(math.pi * u), 0, 18 * math.sin(3 * math.pi * u) * math.sin(math.pi * u)))
    c.curve(pad['stick_l'], 'rotation', 2.85, 1.4, lambda u: (0, 0, -22 * math.sin(3 * math.pi * u) * math.sin(math.pi * u)))
    c.wiggle(pad['stick_r'], 3.0, 1.1, amp=(16, 0, 0), cycles=2)
    c.presses(pad['cross'], (2.95, 3.35, 3.75), depth=0.35)
    c.presses(pad['circle'], (3.15, 3.55), depth=0.35)
    c.squash(pad['pad'], 4.4, 0.15, 0.35)
    return m


def dualsense(m, name, cx, cz):
    """The DualSense lying on the table: white wings, its black middle, the touchpad with its light either side."""
    white, black = '#E8E9EE', '#1C1D22'
    pad = m.part(name, (cx, 0, cz))
    pad.box((cx - 9, 0, cz - 3.5), (cx + 9, 3, cz + 3.5), white, name=f'{name}_body',
            top=[R(5, 3, 8, 4, black), P(9, 4, '#5A5C66')])
    pad.box((cx - 9, 0, cz + 3.5), (cx - 4, 2.6, cz + 9.5), white, name=f'{name}_grip_l')
    pad.box((cx + 4, 0, cz + 3.5), (cx + 9, 2.6, cz + 9.5), white, name=f'{name}_grip_r')
    bits = {'pad': pad}
    bits['touch'] = parts.button(pad, f'{name}_touch', (cx - 3, 3, cz - 3.5), (cx + 3, 3.35, cz - 0.5), '#F2F3F6')
    bits['lamps'] = [parts.light(pad, f'{name}_light_{k}', (x0, 3, cz - 3.4), (x0 + 0.8, 3, cz - 0.5), '#4A8CFF', face='top')
                     for k, x0 in enumerate((cx - 3.9, cx + 3.1))]
    bits['dpad'] = parts.cross(pad, f'{name}_dpad', cx - 6.5, 3, cz - 1, size=4, h=0.45, colour='#C8CAD2')
    bits['stick_l'] = parts.stick(pad, f'{name}_stick_l', cx - 2.5, 3, cz + 1.8, colour='#141418', cap='#26262C', w=2.4)
    bits['stick_r'] = parts.stick(pad, f'{name}_stick_r', cx + 2.5, 3, cz + 1.8, colour='#141418', cap='#26262C', w=2.4)
    for key, (dx, dz) in (('triangle', (6.5, -2.7)), ('circle', (8.2, -1)), ('cross', (6.5, 0.7)), ('square', (4.8, -1))):
        bits[key] = parts.button(pad, f'{name}_{key}', (cx + dx - 0.6, 3, cz + dz - 0.6), (cx + dx + 0.6, 3.45, cz + dz + 0.6), '#B8BAC4')
    return bits


@card('ps5')
def ps5(mid):
    m = Model(mid, 'PlayStation 5', DESK, note='the first PS5 standing on its stand, its white wings round the black '
              'core, and its DualSense; its focused clip wakes it from the pad, runs blue light up the core, stretches '
              'its wings out and back, spins a disc out of the slot and back in, and hops the pad')
    white, core = '#ECEDF1', '#16171C'
    stand = m.part('stand', (0, 0, 0))
    for i, (w, d, lift) in enumerate(((16, 6, 0.0), (6, 16, 0.01), (12, 12, 0.02))):
        stand.box((-w / 2, lift, -d / 2), (w / 2, 2 + lift, d / 2), '#1A1B20', rim=False, name=f'stand_{i}',
                  flat=('front', 'back', 'left', 'right', 'bottom'))
    body = stand.part('body', (0, 2.02, 0))
    # the core stands a little proud of the wings front and back, hiding the flares where they dip into it
    body.box((-2, 2.02, -15.6), (2, 42, 15.6), core, name='core',
             front=[R(1, 30, 2, 1, '#3A3B44'), R(1, 33, 2, 1, '#3A3B44'), R(1, 37, 2, 2, '#060608')],
             top=[VENTS(0, 1, 4, 28, 'base-1', period=2)])
    lamps = []
    for k, (x0, y0) in enumerate(((-2.3, 30), (1.7, 30), (-2.3, 36), (1.7, 36))):
        lamps.append(parts.light(body, f'strip{k}', (x0, y0, 15.6), (x0 + 0.6, y0 + 5.5, 15.6), '#4A90FF'))
    wings = {}
    for side in (-1, 1):
        lr = 'lr'[side > 0]
        wing = body.part(f'wing_{lr}', (side * 2, 2.02, 0))
        # an hourglass from the front: a straight piece against the core, rising past it at the top, and two
        # flares tipped out from the waist; the right one's lower flare bulges round the drive
        x0, x1 = sorted((side * 2, side * 4))
        wing.box((x0, 2.02, -15.5), (x1, 46, 15.5), white, name=f'wing{lr}_inner')
        foot = 7 if side > 0 else 5.5
        tilt = math.degrees(math.atan((foot - 4.5) / 22))
        x0, x1 = sorted((side * 3, side * foot))
        slot = [V(1, 2, 16, '#0A0A0C'), V(2, 2, 16, '#26262C')] if side > 0 else []
        wing.box((x0, 2.02, -15.5), (x1, 26, 15.5), white, name=f'wing{lr}_foot', rot=(0, 0, side * tilt),
                 origin=(side * foot, 2.02, 0), front=slot)
        x0, x1 = sorted((side * 2.5, side * 4.5))
        wing.box((x0, 24, -15.5), (x1, 46, 15.5), white, name=f'wing{lr}_top', rot=(0, 0, -side * 5.2),
                 origin=(side * 4.5, 24, 0))
        wings[side] = wing
    # the disc stands in the drive behind its slot, its label to the right
    blu = disc(wings[1], 'disc', 4.2, 11, 7.5, 6.5, '#C8CCD8', ('#2A2A7A', '#F0F0F4'), '#8E96D0', upright=True)
    pad = dualsense(m, 'pad', 13, 22)

    c = m.clip('focused', 5.0)
    c.press(pad['touch'], 0.05, depth=0.25)
    for lamp in pad['lamps']:
        c.show(lamp, [(0.15, 4.8)], lamp.out)
    for k, lamp in enumerate(lamps):
        c.show(lamp, [(0.3 + 0.15 * (k // 2), 4.7)], lamp.out)
    c.curve(body, 'scale', 0.85, 1.1, lambda u: (-0.04 * math.sin(math.pi * u), 0.07 * math.sin(math.pi * u), -0.04 * math.sin(math.pi * u)))
    c.swing(wings[-1], 0.9, 1.1, (0, 0, 10), hold=0.15)
    c.swing(wings[1], 0.9, 1.1, (0, 0, -10), hold=0.15)
    c.wiggle(pad['stick_l'], 0.95, 0.9, amp=(14, 0, 0), cycles=2)
    # all the way out of the slot before it spins, or its back half would swing into the wing and the core
    c.tween(blu, 'position', 2.1, 0.35, (0, 0, 15), ease='out')
    c.pop(blu, 2.45, 0.8, (0, 4, 0), spin=(0, 360, 0))
    c.tween(blu, 'position', 3.3, 0.35, (0, 0, -15), ease='in')
    c.squash(stand, 3.65, 0.08, 0.4)
    c.presses(pad['cross'], (3.75, 4.0), depth=0.35)
    c.press(pad['triangle'], 3.9, depth=0.35)
    c.hop(pad['pad'], 4.15, dur=0.6, height=3, squash=0.16, lean=(0, 0, 10))
    return m


def in_out_back(u, s=1.6):
    """Easing with a wind-up before and an overshoot after, for turns that feel thrown."""
    c = s * 1.525
    if u < 0.5:
        return (2 * u) ** 2 * ((c + 1) * 2 * u - c) / 2
    return ((2 * u - 2) ** 2 * ((c + 1) * (2 * u - 2) + c) + 2) / 2


@card('psp')
def psp(mid):
    m = Model(mid, 'PSP', UPRIGHT, note='a piano-black PSP-1000 standing up, a made-up shooter on its screen; its '
              'focused clip turns it round, springs the UMD door open and flips the UMD out and back, turns it to face '
              'you again, lights POWER and flies the ship on the screen')
    black, silver, key = '#17171C', '#B8BCC4', '#33333C'
    body = m.part('body', (0, 0, 0))
    body.box((-18, 0, -3.5), (18, 24, 3.5), black, name='shell',
             front=[R(3, 2, 30, 16, '#0B0B0F'), SCREEN(4, 3, 28, 14, 'space', planet='#E06A3A'), T('c', 18, 'PSP', '#9EA3AD'),
                    R(3, 20, 3, 1, key), R(7, 20, 2, 1, key), R(10, 20, 2, 1, key), R(24, 20, 2, 1, key),
                    R(27, 20, 2, 1, key), R(30, 20, 3, 1, key), P(34, 17, '#20302A'), H(0, 23, 36, silver)],
             top=[R(2, 2, 5, 3, 'base+1'), R(29, 2, 5, 3, 'base+1')])
    rounded_ends(body, 18, ((3, 2, 22), (2, 5, 19), (1, 8, 16)), -3.5, 3.5, black, 'end',
                 front=lambda side, k, w, h: [H(0, h - 1, w, silver), H(0, h - 2, w, 'base+2')] if k == 0 else [])
    dpad = parts.cross(body, 'dpad', -19.5, 15.5, 3.52, size=5, h=0.5, colour='#26262C', flat=False)
    nub = parts.button(body, 'nub', (-20.5, 7.5, 3.52), (-18.5, 9.5, 4.2), '#2A2A30', front=[BTN(0, 0, 'base', 2)])
    face = {}
    for k, (x, y) in (('triangle', (19.5, 17.7)), ('circle', (21.7, 15.5)), ('cross', (19.5, 13.3)), ('square', (17.3, 15.5))):
        face[k] = parts.button(body, k, (x - 0.8, y - 0.8, 3.52), (x + 0.8, y + 0.8, 4.1), '#26262E', front=[BTN(0, 0, 'base+1', 2)])
    lamp = parts.light(body, 'power_lamp', (16, 6, 3.5), (17, 7, 3.5), '#46FF6A')
    # the UMD door in the back, hinged at its foot, the UMD waiting behind it
    door = body.part('door', (0, 4, -3.5))
    door.box((-10, 4, -4.1), (10, 20, -3.5), '#1E1E24', name='door_panel',
             back=[C(10, 8, 6.5, '#2C2C34'), C(10, 8, 5.5, '#24242A'), C(10, 8, 1.2, '#0A0A0C'), H(2, 1, 16, 'base+1.5')])
    umd = body.part('umd', (0, 12, -2.7))
    umd.box((-7, 5, -3.3), (7, 19, -2.1), '#2A2A30', name='umd_shell',
            back=[C(7, 7, 6.6, '#C8CCD8'), C(7, 7, 4.8, '#D04040'), R(2, 6, 10, 2, '#F0D040'), C(7, 7, 1.1, '#202028')])
    ship = parts.pixels(body, 'ship', 'ship', {'#': '#F2F4FF'}, -11, 13, 3.52)

    c = m.clip('focused', 5.2)
    c.tween(body, 'rotation', 0.1, 0.8, (0, 180, 0), ease=in_out_back)
    c.swing(door, 0.95, 1.7, (-75, 0, 0), hold=0.7)
    c.pop(umd, 1.2, 0.9, (0, 5, -11), spin=(0, 0, 360))
    c.squash(body, 2.65, 0.08, 0.3)
    c.tween(body, 'rotation', 2.8, 0.8, (0, 180, 0), ease=in_out_back)
    c.show(lamp, [(3.65, 5.0)], lamp.out)
    c.path(ship, 3.7, 1.1, [(4, 2, 0), (9, -1, 0), (14, 2, 0), (8, 0, 0)])
    c.curve(dpad, 'rotation', 3.7, 1.0, lambda u: (0, 14 * math.sin(4 * math.pi * u), 0))
    c.presses(face['cross'], (3.9, 4.2, 4.5), depth=0.4, axis=(0, 0, -1))
    c.press(nub, 3.8, depth=0.3, axis=(0, 0, -1))
    c.hop(body, 4.7, dur=0.45, height=2, squash=0.1)
    return m


@card('psvita')
def psvita(mid):
    m = Model(mid, 'PlayStation Vita', UPRIGHT, note='the first PS Vita, a black PCH-1000 standing up, a made-up '
              'platformer on its screen; its focused clip wakes it with the PS button, leans with the play as both '
              'sticks and the buttons run a figure across the screen, jolts at the finish and hops')
    black, key = '#16161B', '#2C2C34'
    body = m.part('body', (0, 0, 0))
    body.box((-17, 0, -2.5), (17, 24, 2.5), black, name='shell',
             front=[R(1, 2, 32, 17, '#0A0A0E'), SCREEN(2, 3, 30, 15, 'sky'), T('c', 19, 'PSVITA', '#8A8E98')])

    def ends(side, k, w, h):
        ops = [H(0, h - 1, w, '#B8BCC4')] if k == 0 else []
        if k == 0 and side > 0:
            ops += [R(0, h - 5, 2, 1, key)]
        return ops
    rounded_ends(body, 17, ((3, 1, 23), (2, 3, 21), (2, 6, 18), (1, 9, 15)), -2.5, 2.5, black, 'end', front=ends)
    dpad = parts.cross(body, 'dpad', -20.5, 18, 2.52, size=5, h=0.5, colour='#24242A', flat=False)
    stick_l = face_stick(body, 'stick_l', -20.5, 11, 2.52, w=3.2)
    stick_r = face_stick(body, 'stick_r', 20.5, 11, 2.52, w=3.2)
    ps_btn = parts.button(body, 'ps_button', (-22, 3.5, 2.52), (-20, 5.5, 3.1), '#2A2A32', front=[BTN(0, 0, 'base', 2)])
    glow = parts.light(body, 'ps_glow', (-22.6, 2.9, 2.5), (-19.4, 6.1, 2.5), '#3A8CFF')
    for k, x in enumerate((19, 22)):
        body.box((x - 0.8, 3.6, 2.52), (x + 0.8, 4.4, 2.9), key, rim=False, name=f'start_select{k}')
    face = {}
    for k, (x, y) in (('triangle', (20.5, 20.2)), ('circle', (22.7, 18)), ('cross', (20.5, 15.8)), ('square', (18.3, 18))):
        face[k] = parts.button(body, k, (x - 0.8, y - 0.8, 2.52), (x + 0.8, y + 0.8, 3.1), '#24242C', front=[BTN(0, 0, 'base+1', 2)])
    hero = parts.pixels(body, 'hero', 'hero', {'#': '#FFE6A0'}, -11, 14, 2.52)

    c = m.clip('focused', 5.0)
    c.press(ps_btn, 0.05, depth=0.3, axis=(0, 0, -1))
    c.show(glow, [(0.15, 4.8)], glow.out)
    c.path(hero, 0.5, 2.9, [(6, 0, 0), (12, 0, 0), (18, 0, 0), (10, 0, 0)])
    for t in (0.95, 1.65, 2.4):
        c.press(face['cross'], t, depth=0.4, axis=(0, 0, -1))
        c.hop(hero, t + 0.03, dur=0.45, height=4, squash=0.0)
    c.curve(body, 'rotation', 0.6, 2.8, lambda u: (0, 0, 9 * math.sin(3 * math.pi * u) * math.sin(math.pi * u)))
    c.curve(stick_l, 'rotation', 0.6, 2.8, lambda u: (0, 24 * math.sin(3 * math.pi * u) * math.sin(math.pi * u), 0))
    c.wiggle(stick_r, 1.9, 1.1, amp=(20, 0, 0), cycles=2)
    c.press(face['triangle'], 3.45, depth=0.4, axis=(0, 0, -1))
    c.press(face['square'], 3.45, depth=0.4, axis=(0, 0, -1))
    c.shake(body, 3.5, 0.4, amp=(0.8, 0.4, 0))
    c.curve(dpad, 'rotation', 3.0, 0.5, lambda u: (12 * math.sin(2 * math.pi * u), 0, 0))
    c.hop(body, 4.1, dur=0.6, height=3, squash=0.14)
    return m
