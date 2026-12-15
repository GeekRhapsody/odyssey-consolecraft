"""Atari's consoles: the 2600, 5200 and 7800, the Jaguar alone and with its CD, and the Lynx."""
import math

from craft import TABLE, UPRIGHT, C, F, GRAD, H, P, R, SCREEN, T, VENTS, WOOD, Model, parts
from systems import card

RAINBOW = ('#D8402C', '#EE7A1E', '#F2C230', '#3AA64A', '#3468D8')


def stir(amp, loops):
    """A tilt going round loops times, growing out of rest and dying back into it: a stick being stirred."""
    def fn(u):
        e = amp * math.sin(math.pi * u)
        return (e * math.sin(2 * math.pi * loops * u), 0, e * math.cos(2 * math.pi * loops * u))
    return fn


def cx40(parent, name, cx, cz, size=10, base_h=3, height=7):
    """The CX40 joystick: its square base with the orange ring round the stick's boot, the stick (.stick) and the red
    fire button (.fire) at the base's back left corner."""
    part = parent.part(name, (cx, 0, cz))
    s = size / 2
    part.box((cx - s, 0, cz - s), (cx + s, base_h, cz + s), '#2A2A2E', name=f'{name}_base',
             top=[C(s, s, s - 1.1, '#E07A2A'), C(s, s, s - 1.9, 'base')])
    part.box((cx - 1.5, base_h, cz - 1.5), (cx + 1.5, base_h + 1, cz + 1.5), '#19191C', name=f'{name}_boot', rim=False)
    stick = part.part(f'{name}_stick', (cx, base_h, cz))
    stick.box((cx - 0.75, base_h + 0.5, cz - 0.75), (cx + 0.75, base_h + height, cz + 0.75), '#18181B', rim=False,
              name=f'{name}_shaft')
    fire = part.part(f'{name}_fire', (cx - s + 1.7, base_h, cz - s + 1.7))
    fire.box((cx - s + 0.6, base_h, cz - s + 0.6), (cx - s + 2.8, base_h + 0.8, cz - s + 2.8), '#E2432C',
             name=f'{name}_button', rim=False)
    part.stick, part.fire = stick, fire
    return part


def label(w, bg, sky, sun, title):
    """A made-up game's label across the top of a cartridge's face, w pixels wide and 4 high."""
    return [R(1, 0, w - 2, 4, bg), R(2, 1, w - 4, 2, sky), P(w - 4, 1, sun), H(2, 2, (w - 4) // 2, (sky, -1.2)),
            H(2, 3, (w - 4) * 2 // 3, title)]


@card('atari2600')
def atari2600(mid):
    m = Model(mid, 'Atari 2600', TABLE, note='the four-switch woody, a cartridge in its slot and its CX40 joystick in '
              'front; its focused clip pops the cartridge up in a spin and back, flicks the four switches in a ripple, '
              'waggles the stick round while the fire button pumps, and hops the joystick')
    black, orange, silver, wood = '#2B2927', '#E07A2A', '#CDD1D8', '#70472A'
    body = m.part('body', (0, 0, 0))
    deck_top = [F(1, 1, 46, 12, orange), R(18, 4, 12, 4, '#0B0B0D'), H(18, 8, 12, 'base+0.8')]
    for x in (4, 10, 34, 40):
        deck_top += [R(x, 5, 3, 4, '#191817'), H(x - 1, 3, 5, (orange, -0.6))]
    body.box((-24, 0, -16), (24, 11, -2), black, name='deck', top=deck_top,
             back=[VENTS(4, 2, 40, 6, 'base-1', period=3, vertical=True)])
    body.box((-23.4, 0, -2), (23.4, 6, 14), black, name='floor')
    # the ribbed top slopes up from the wood panel to the deck: one turned box
    rise = math.degrees(math.atan2(3.4, 18.5))
    body.box((-23.5, 2, -2.5), (23.5, 7, 16.5), black, name='ribs', rot=(rise, 0, 0), origin=(0, 7, 16.5),
             top=[VENTS(0, 0, 47, 19, 'base-1.4', period=2)])
    body.box((-24, 0, 14), (24, 7, 16.5), wood, name='wood',
             front=[WOOD(0, 0, 48, 7, wood), T(-22, 1, 'ATARI', '#C8B08A')])
    switches = []
    for k, x in enumerate((-18.5, -12.5, 11.5, 17.5)):
        sw = body.part(f'switch{k}', (x, 11, -9.5))
        sw.box((x - 0.6, 11, -10.1), (x + 0.6, 13.8, -8.9), silver, rim=False, name=f'switch{k}_lever')
        switches.append(sw)
    cart = body.part('cart', (0, 7, -10))
    cart.box((-5.5, 7, -11.5), (5.5, 16, -8.5), '#222226', name='cart_shell',
             front=label(11, '#ECE4CC', '#3858B8', '#F2C230', '#C02828'),
             top=[VENTS(1, 1, 9, 1, 'base-1.2', period=2, vertical=True)])
    joy = cx40(m, 'joystick', -15, 25)

    c = m.clip('focused', 5.0)
    c.press(cart, 0.0, depth=0.8, dur=0.25)
    c.pop(cart, 0.22, 1.2, (0, 16, 0), spin=(0, 360, 0))
    c.squash(body, 1.42, 0.12, 0.42)
    c.tween(switches[0], 'rotation', 1.65, 0.16, (-34, 0, 0), ease='out_back')
    for k, sw in enumerate(switches[1:]):
        c.curve(sw, 'rotation', 1.85 + 0.14 * k, 0.36, lambda u: (-34 * math.sin(math.pi * u), 0, 0))
    c.curve(joy.stick, 'rotation', 2.3, 1.6, stir(22, 3))
    c.presses(joy.fire, (2.45, 2.75, 3.05, 3.35), depth=0.5, dur=0.18)
    c.wiggle(joy, 2.4, 1.3, amp=(0, 0, 4), cycles=3)
    c.hop(joy, 4.0, dur=0.6, height=3.5, squash=0.22)
    c.tween(switches[0], 'rotation', 4.7, 0.16, (34, 0, 0))
    return m


@card('atari5200')
def atari5200(mid):
    m = Model(mid, 'Atari 5200', TABLE, note='the four-port 5200, a cartridge in its slot and its controller in front; '
              "its focused clip switches on, chomps the controller compartment's lid twice and gulps the cartridge "
              'down and back up, then runs over the keypad while the stick circles and the side buttons fire')
    black, silver = '#232325', '#C2C6CC'
    body = m.part('body', (0, 0, -4))
    top = [R(15, 2, 16, 5, '#0B0B0D'), H(15, 7, 16, 'base+0.8'),
           VENTS(2, 2, 12, 5, 'base-1.3', period=2, vertical=True), VENTS(33, 2, 11, 5, 'base-1.3', period=2, vertical=True),
           GRAD(0, 9, 46, 7, '#D2D6DC', '#A8ACB4', 3), T(3, 10, 'ATARI 5200', '#3C3C44'),
           VENTS(2, 18, 32, 2, 'base-1.3', period=2, vertical=True), R(36, 16, 8, 6, 'base-0.8')]
    ports = [R(4, 2, 38, 4, '#18181A')] + [R(x, 3, 7, 2, '#050506') for x in (6, 15, 24, 33)]
    body.box((-23, 0, -10), (23, 7, 14), black, name='front', top=top, front=ports)
    body.box((-23, 0, -22), (23, 6.4, -10), black, name='rear', top=[R(2, 1, 42, 9, '#0E0E10')])
    lid = body.part('lid', (0, 7, -21.5))
    lid.box((-22.5, 6.42, -21.5), (22.5, 7, -10.05), black, name='lid_panel', top=[R('c', -2, 8, 1, 'base-1')])
    cart = body.part('cart', (0, 1, -5.5))
    cart.box((-7, 3.5, -7), (7, 11, -4), '#2A2A2E', name='cart_shell',
             front=label(14, silver, '#2E9A5A', '#F2C230', '#2A2A30'),
             top=[VENTS(1, 1, 12, 1, 'base-1.2', period=2, vertical=True)])
    power = parts.button(body, 'power', (14, 7.02, 7), (19, 7.6, 10), '#3A3A3E', top=[H(1, 1, 3, '#8A8A90')])
    lamp = parts.light(body, 'power_lamp', (12, 7, 8), (13, 7, 9), '#FF3A2A', face='top')

    ctrl = m.part('ctrl', (-12, 0, 27))
    ctrl.box((-17, 0, 17), (-7, 3, 37), black, name='ctrl_body',
             top=[P(2, 1, '#D8D8D8'), P(5, 1, '#D8D8D8'), P(8, 1, '#D8D8D8'), C(5, 4.5, 2.4, '#141416'),
                  R(0, 8, 10, 2, silver), R(1, 10, 8, 9, '#141416')])
    fires = [parts.button(ctrl, name, (x0, 1, 19), (x1, 2.4, 22), '#E8742C')
             for name, x0, x1 in (('fire_l', -17.5, -17), ('fire_r', -7, -6.5))]
    stick = ctrl.part('stick', (-12, 3, 21.5))
    stick.box((-12.6, 3, 20.9), (-11.4, 6.6, 22.1), '#1A1A1C', rim=False, name='stick_shaft')
    stick.box((-13.3, 6.4, 20.2), (-10.7, 9, 22.8), '#1E1E22', name='stick_knob',
              front=[VENTS(0, 0, 3, 3, 'base-1', period=2, vertical=True)])
    keys = []
    for r in range(4):
        for col in range(3):
            x, z = -14.5 + 2.5 * col, 28.8 + 2 * r
            keys.append(parts.button(ctrl, f'key{3 * r + col}', (x - 0.9, 3, z - 0.6), (x + 0.9, 3.5, z + 0.6),
                                     '#303036', top=[P(0, 0, '#E2D480')]))

    def gulp(u):
        # down into the slot fast, then back up past rest and settling
        if u < 0.35:
            return (0, -3.5 * math.sin(math.pi * u / 0.35), 0)
        v = (u - 0.35) / 0.65
        return (0, 1.6 * math.sin(math.pi * v) * (1 - v), 0)

    c = m.clip('focused', 5.2)
    c.press(power, 0.15, depth=0.45)
    c.show(lamp, [(0.25, 5.0)], lamp.out)
    for t in (0.5, 1.1):
        c.swing(lid, t, 0.5, (-42, 0, 0))
        c.squash(body, t + 0.45, 0.06, 0.3)
    c.curve(cart, 'position', 1.75, 0.8, gulp)
    c.squash(body, 1.95, 0.12, 0.4)
    for k, key in enumerate(keys):
        c.press(key, 2.5 + 0.09 * k, depth=0.4, dur=0.16)
    c.curve(stick, 'rotation', 2.6, 1.6, stir(18, 3))
    c.press(fires[0], 3.7, depth=0.4, axis=(1, 0, 0))
    c.press(fires[1], 4.0, depth=0.4, axis=(-1, 0, 0))
    c.hop(ctrl, 4.35, dur=0.6, height=3, squash=0.18)
    return m


@card('atari7800')
def atari7800(mid):
    m = Model(mid, 'Atari 7800', TABLE, note='the ProSystem, a cartridge in its slot and its ProLine joystick in front; '
              'its focused clip switches on, flips the cartridge out end over end and back, steers the ProLine stick '
              'round a figure of eight while its two fire buttons take turns, and ends with a happy wobble')
    black, silver = '#2A2A2D', '#C8CBD0'
    body = m.part('body', (0, 0, -1))
    band = [GRAD(0, 13, 48, 7, '#D6D9DE', '#AEB2B8', 3), T(3, 14, 'ATARI 7800', '#46464E')]
    band += [H(3 + 9 * i, 19, 9, col) for i, col in enumerate(RAINBOW)]
    body.box((-24, 0, -17), (24, 6, 11), black, name='shell', top=[
        VENTS(4, 1, 40, 2, 'base-1.3', period=2, vertical=True), R(17, 5, 14, 6, '#0B0B0D'), H(17, 11, 14, 'base+0.8')]
        + band, left=[H(1, 2, 26, 'base-0.8')], right=[H(1, 2, 26, 'base-0.8')])
    body.box((-24, 0, 11), (24, 4, 15), black, name='lip',
             top=[R(4, 1, 4, 2, '#18181A'), R(11, 1, 4, 2, '#18181A'), R(32, 1, 4, 2, '#18181A'),
                  R(39, 1, 4, 2, '#18181A'), P(10, 1, '#3A1414')])
    power = parts.button(body, 'power', (-19.6, 4.02, 12.2), (-16.4, 4.6, 13.8), '#3C3C40')
    parts.button(body, 'pause', (-12.6, 4.02, 12.2), (-9.4, 4.6, 13.8), '#3C3C40')
    reset = parts.button(body, 'reset', (15.4, 4.02, 12.2), (18.6, 4.6, 13.8), '#3C3C40')
    lamp = parts.light(body, 'power_lamp', (-14, 4, 12), (-13, 4, 13), '#FF3A2A', face='top')
    cart = body.part('cart', (0, 1, -8.5))
    cart.box((-6, 1, -10), (6, 10, -7), '#2C2C30', name='cart_shell',
             front=label(12, '#E8E4D8', '#7A3AB8', '#F2C230', '#D8402C'),
             top=[VENTS(1, 1, 10, 1, 'base-1.2', period=2, vertical=True)])

    # the ProLine: a long base with the stick at its far end and a fire button either side of it
    joy = m.part('joy', (-16, 0, 27))
    joy_top = [R(1, 7, 6, 8, silver), H(2, 9, 4, '#3C3C44'), H(2, 11, 3, '#6A6A72')]
    joy_top += [P(1 + i, 13, col) for i, col in enumerate(RAINBOW)]
    joy.box((-20, 0, 19), (-12, 3, 35), '#232326', name='joy_base', top=joy_top + [C(4, 3, 2.2, '#141416')])
    stick = joy.part('stick', (-16, 3, 22))
    stick.box((-16.6, 3, 21.4), (-15.4, 8.5, 22.6), '#1A1A1C', rim=False, name='stick_shaft')
    stick.box((-17.5, 8, 20.5), (-14.5, 10.6, 23.5), '#202024', name='stick_knob',
              front=[VENTS(0, 0, 3, 3, 'base-1', period=2, vertical=True)],
              right=[VENTS(0, 0, 3, 3, 'base-1', period=2, vertical=True)])
    fire_l = parts.button(joy, 'fire_l', (-20.7, 0.8, 20.5), (-20, 2.6, 23.5), '#EC5A2A')
    fire_r = parts.button(joy, 'fire_r', (-12, 0.8, 20.5), (-11.3, 2.6, 23.5), '#EC5A2A')

    c = m.clip('focused', 5.0)
    c.press(power, 0.1, depth=0.45)
    c.show(lamp, [(0.2, 4.85)], lamp.out)
    c.press(cart, 0.45, depth=0.7, dur=0.22)
    c.pop(cart, 0.62, 1.3, (0, 17, 3), spin=(360, 0, 0))
    c.squash(body, 1.92, 0.12, 0.42)
    c.press(reset, 2.1, depth=0.45)
    c.curve(stick, 'rotation', 2.25, 1.8, lambda u: (20 * math.sin(math.pi * u) * math.sin(4 * math.pi * u), 0,
                                                     20 * math.sin(math.pi * u) * math.sin(2 * math.pi * u)))
    for k, t in enumerate((2.45, 2.75, 3.05, 3.35, 3.65)):
        c.press(fire_l if k % 2 == 0 else fire_r, t, depth=0.4, dur=0.18, axis=(1, 0, 0) if k % 2 == 0 else (-1, 0, 0))
    c.wiggle(body, 4.05, 0.75, amp=(0, 7, 0), cycles=2)
    c.hop(joy, 4.1, dur=0.55, height=2.5, squash=0.16)
    return m


def jaguar(mid, title, cd):
    """The Jaguar and its controller, with the cartridge in its slot (cd=False) or the Jaguar CD sitting on it."""
    black, red = '#242427', '#D63C2A'
    shows = ('the Jaguar CD sitting on the Jaguar' if cd else 'the black Jaguar, a cartridge in its slot') + \
        ', its controller in front'
    does = ('swings the CD lid up, sends a CD spinning out and back, shuts the lid with a bounce, switches on, plays '
            'on the pad and gives a little pounce' if cd else
            'switches on with a shiver of the cartridge, plays on the pad, then pounces at the controller, which '
            'leaps out of the way, and both walk back')
    m = Model(mid, title, TABLE, note=f'{shows}; its focused clip {does}')
    body = m.part('body', (0, 0, -2))
    body.box((-20, 0, -18), (20, 3, 15), black, name='skirt')
    body.box((-18, 3, -18), (18, 6, 12), black, name='shell',
             top=[C(22, 17, 8, 'base-0.7'), C(22, 17, 6.8, 'base-0.3'), T(1, 25, 'JAGUAR', red)])
    body.box((-13, 6, -18), (13, 10, -8), black, name='rear',
             top=[] if cd else [R(5, 3, 16, 4, '#0A0A0C'), H(5, 7, 16, 'base+0.8')])
    for side, (x0, x1) in (('l', (-20, -13)), ('r', (13, 20))):
        body.box((x0, 3.02, -18.5), (x1, 9, -6.5), black, name=f'fins_{side}',
                 top=[VENTS(0, 0, 7, 12, 'base-1.4', period=2, vertical=True)],
                 front=[VENTS(0, 0, 7, 6, 'base-1.4', period=2, vertical=True)],
                 left=[VENTS(0, 0, 12, 6, 'base-1.2', period=2)], right=[VENTS(0, 0, 12, 6, 'base-1.2', period=2)])
    body.box((-9, 0.02, 10), (9, 5, 18), black, name='chin',
             top=[P(4, 4, '#3A1612')], front=[H(3, 2, 12, '#8A8A92')])
    power = parts.button(body, 'power', (-2, 5.02, 13.5), (2, 5.6, 15.5), red, top=[H(1, 0, 2, 'base+1')])
    lamp = parts.light(body, 'power_lamp', (-5, 5, 14), (-4, 5, 15), '#FF3424', face='top')

    pad = m.part('pad', (-14, 0, 30))
    pad.box((-22, 0, 22), (-6, 3, 37), black, name='pad_body',
            top=[T(3, 0, 'ATARI', 'base-1.2', tiny=True), P(6, 4, '#8A8A92'), P(9, 4, '#8A8A92'),
                 R(3, 6, 9, 9, '#18181B')]
            + [R(4 + 3 * col, 7 + 2 * r, 2, 1, '#45454C') for r in range(4) for col in range(3)])
    pad.box((-22, 0, 37), (-17, 2.6, 40), black, name='grip_l')
    pad.box((-11, 0, 37), (-6, 2.6, 40), black, name='grip_r')
    pad.box((-18, 0, 20.6), (-10, 3.6, 22), black, name='ridge')
    dpad = parts.cross(pad, 'dpad', -19, 3, 25.5, size=5, h=0.5, colour='#1A1A1D')
    abc = [parts.button(pad, key, (x - 0.9, 3, z - 0.9), (x + 0.9, 3.6, z + 0.9), red, top=[P(0, 0, 'base+1')])
           for key, x, z in (('btn_c', -12, 26.5), ('btn_b', -10, 25), ('btn_a', -8, 23.5))]

    if cd:
        unit = body.part('cd_unit', (0, 6, -3))
        for i, (w, d, lift) in enumerate(((19, 8, 0.0), (8, 19, 0.01), (14, 14, 0.02))):
            unit.box((-w / 2, 6.02 + lift, -3 - d / 2), (w / 2, 11 + lift, -3 + d / 2), black, rim=False, name=f'cd_body_{i}',
                     top=[H(1, 0, w - 2, 'base+0.8')], front=[H(0, 1, w, 'base-0.6')])
        unit.box((-8, 9, -17.98), (8, 13, -12), black, name='cd_tower', top=[R(2, 2, 12, 2, '#0A0A0C')])
        # hinged along its top's back edge: opened this wide about its bottom edge, its back would swing into the tower
        lid = unit.part('lid', (0, 12.5, -11))
        for i, (w, d, lift) in enumerate(((16, 7, 0.0), (7, 16, 0.01), (12, 12, 0.02))):
            top = ([R(2, 2, 8, 3, '#3C3C44'), H(3, 2, 3, '#5A5A64'), T('c', 6, 'CD', red)] if i == 2
                   else [H(1, 0, w - 2, 'base+0.8')])
            lid.box((-w / 2, 11.05 + lift, -3 - d / 2), (w / 2, 12.5 + lift, -3 + d / 2), '#2C2C30', rim=False,
                    name=f'lid_{i}', top=top, flat=('front', 'back', 'left', 'right'))
        cd_disc = parts.disc(unit, 'cd', 0, 9.6, -3, r=6, colour='#C8CDD8', label=('#E8E2D0', '#D63C2A'))
    else:
        cart = body.part('cart', (0, 6, -12.75))
        cart.box((-7, 6.02, -14), (7, 14, -11.5), '#2A2A2E', name='cart_shell',
                 front=label(14, '#ECE6D4', '#2E6AB8', '#F2C230', '#D63C2A'))
        cart.box((-7.4, 14, -14.3), (7.4, 15.4, -11.2), '#2E2E32', name='cart_grip',
                 top=[H(1, 1, 13, 'base+0.8')])

    c = m.clip('focused', 5.2 if not cd else 5.0)
    if cd:
        c.press(power, 0.1, depth=0.45)
        c.show(lamp, [(0.2, 4.85)], lamp.out)
        c.swing(lid, 0.4, 2.0, (-95, 0, 0), hold=0.8)
        c.pop(cd_disc, 0.75, 1.0, (0, 14, 0), spin=(0, 720, 0))
        c.squash(unit, 2.4, 0.16, 0.42)
        t_pad = 2.65
    else:
        c.press(power, 0.1, depth=0.45)
        c.show(lamp, [(0.2, 5.05)], lamp.out)
        c.shake(cart, 0.3, 0.6, amp=(0.6, 0, 0), cycles=6)
        c.squash(body, 0.3, 0.06, 0.4)
        t_pad = 0.95
    c.wiggle(dpad, t_pad, 0.9, amp=(10, 0, 10), cycles=2)
    for k, b in enumerate(abc):
        c.press(b, t_pad + 0.15 + 0.2 * k, depth=0.45)
    c.wiggle(pad, t_pad + 0.1, 1.0, amp=(0, 6, 0), cycles=2)
    if cd:
        c.hop(body, 4.15, dur=0.55, height=2.5, squash=0.12)
        return m
    # the pounce: crouch with the front low, leap at the controller, land, then walk back
    t = 2.45
    c.curve(body, 'scale', t, 0.35, lambda u: (0.08 * math.sin(math.pi * u), -0.14 * math.sin(math.pi * u),
                                               0.08 * math.sin(math.pi * u)))
    c.curve(body, 'rotation', t, 0.9, lambda u: (6 * math.sin(math.pi * u / 0.4) if u < 0.4
                                                 else -8 * math.sin(math.pi * (u - 0.4) / 0.6), 0, 0))
    c.tween(body, 'position', t + 0.3, 0.42, (0, 0, 6), ease='out')
    c.curve(body, 'position', t + 0.3, 0.42, lambda u: (0, 6 * 4 * u * (1 - u), 0))
    c.squash(body, t + 0.72, 0.16, 0.42)
    c.hop(pad, t + 0.28, dur=0.55, height=5, squash=0.2)
    c.tween(pad, 'position', t + 0.36, 0.4, (0, 0, 8), ease='out')
    c.tween(body, 'position', 3.7, 0.7, (0, 0, -6))
    c.curve(body, 'position', 3.7, 0.7, lambda u: (0, 1.2 * abs(math.sin(2 * math.pi * u)), 0))
    c.tween(pad, 'position', 3.95, 0.6, (0, 0, -8))
    c.wiggle(body, 4.55, 0.55, amp=(0, 5, 0), cycles=1.5)
    return m


@card('atarijaguar')
def atarijaguar(mid):
    return jaguar(mid, 'Atari Jaguar', cd=False)


@card('atarijaguarcd')
def atarijaguarcd(mid):
    return jaguar(mid, 'Atari Jaguar CD', cd=True)


@card('atarilynx')
def atarilynx(mid):
    m = Model(mid, 'Atari Lynx', UPRIGHT, note='a Lynx II standing up, a made-up game on its screen; its focused clip '
              'pops the game card up out of its slot and back, switches on, hops the figure on the screen, then FLIP '
              'turns the Lynx upside down round its picture, which stays upright, plays the other buttons and turns '
              'it back')
    shell, keycap, bezel, orange = '#3A3B40', '#26272B', '#1D1E22', '#F07A1A'
    stand = m.part('stand', (0, 0, 0))
    body = stand.part('body', (0, 12, 0))
    col_l = [R(4, 9, 2, 2, keycap), R(4, 13, 2, 2, keycap), R(4, 17, 2, 2, keycap), P(5, 5, '#1E3A22')]
    col_r = [R(28, 8, 2, 2, keycap), R(28, 11, 2, 2, keycap), R(28, 14, 2, 2, keycap), R(28, 17, 2, 2, keycap)]
    marks = [H(2, y, 2, orange) for y in (9, 13, 17)] + [H(30, y, 2, orange) for y in (8, 11, 14, 17)]
    body.box((-17, 0, -4), (17, 24, 4), shell, name='core',
             front=[R(7, 1, 20, 22, bezel), T('c', 2, 'LYNX', orange), H(13, 20, 8, '#7A7A82')]
             + col_l + col_r + marks,
             top=[R(19, 2, 12, 2, 'base-1.2')])
    grip_front = [VENTS(2, 6, 5, 7, 'base-1.2', period=2, vertical=True)]
    body.box((-26, 2, -5), (-17, 22, 5), shell, name='grip_l')
    body.box((17, 2, -5), (26, 22, 5), shell, name='grip_r', front=grip_front)
    for side, (x0, x1) in (('l', (-27, -26)), ('r', (26, 27))):
        body.box((x0, 5, -4), (x1, 19, 4), shell, name=f'end_{side}')
    body.box((-15, 3, -6.5), (15, 21, -4), shell, name='hump', back=[R(4, 3, 22, 12, 'base-0.6')])
    dpad = parts.cross(body, 'dpad', -21.5, 12, 5, size=6, h=0.6, colour=keycap, flat=False)
    btn = {}
    for key, (x, y) in (('a1', (18.5, 17)), ('b1', (22, 17)), ('a2', (18.5, 4.5)), ('b2', (22, 4.5))):
        btn[key] = parts.button(body, key, (x, y, 5), (x + 2.6, y + 2.6, 5.6), keycap, front=[P(0, 0, 'base+1.2')])
    on = parts.button(body, 'on', (-13, 13, 4), (-11, 15, 4.5), keycap)
    flip = parts.button(body, 'flip', (11, 8, 4), (13, 10, 4.5), keycap)
    lamp = parts.light(body, 'power_lamp', (-12, 18, 0), (-11, 19, 4), '#4CFF5A')
    card_ = body.part('card', (10, 16, -5.6))
    card_.box((4, 16, -6.3), (16, 25, -5.3), '#2E2F34', name='card_shell', rim=False,
              back=[R(1, 1, 10, 6, '#ECE4CC'), R(2, 2, 8, 3, '#C04830'), P(7, 2, '#F2C230'), H(2, 6, 6, '#2A2A30')],
              flat=('left', 'right', 'bottom'))
    # the picture sits in front of the glass and turns about the same point as the body, so FLIP can keep it upright
    screen = body.part('screen', (0, 12, 0))
    screen.box((-8, 5, 4.02), (8, 15, 4.32), '#101418', name='glass', rim=False,
               front=[SCREEN(0, 0, 16, 10, 'sky', sky=('#4878E8', '#78A8F8'), ground='#A05428', grass='#48B848')],
               flat=('left', 'right', 'top', 'bottom', 'back'))
    hero = parts.pixels(screen, 'hero', 'hero', {'#': '#F8E040'}, -5, 12, 4.32)

    c = m.clip('focused', 5.4)
    c.press(card_, 0.0, depth=0.6, dur=0.22)
    c.pop(card_, 0.2, 1.15, (0, 15, 0), spin=(0, 360, 0))
    c.squash(stand, 1.35, 0.1, 0.4)
    c.press(on, 1.55, depth=0.4, axis=(0, 0, -1))
    c.show(lamp, [(1.65, 5.25)], lamp.out)
    c.curve(dpad, 'rotation', 1.75, 0.8, lambda u: (0, 14 * math.sin(2 * math.pi * 2 * u), 0))
    for k, t in enumerate((1.85, 2.2)):
        c.press(btn['a1'], t, depth=0.45, axis=(0, 0, -1))
        c.hop(hero, t + 0.03, dur=0.4, height=3, squash=0.0)
        # a star pops out over the hero's head at each hop: one each, as they overlap
        star = parts.item(body, f'star{k}', 'star', {'#': '#F8E040'}, -2.5, 9.5, 0)
        c.pop_out(star, t + 0.08, 0.55, (3 * k - 1.5, 6, 7.4))
    c.press(flip, 2.5, depth=0.4, axis=(0, 0, -1))
    for t0 in (2.65, 3.95):
        c.tween(body, 'rotation', t0, 0.6, (0, 0, 180))
        c.tween(screen, 'rotation', t0, 0.6, (0, 0, -180))
        c.curve(stand, 'position', t0 - 0.05, 0.7, lambda u: (0, 8 * math.sin(math.pi * u), 0))
        c.squash(stand, t0 + 0.65, 0.1, 0.35)
    for k, t in enumerate((3.35, 3.55, 3.75)):
        c.press(btn['a2'] if k % 2 == 0 else btn['b2'], t, depth=0.45, axis=(0, 0, -1))
    c.hop(hero, 3.4, dur=0.45, height=3.5, squash=0.0)
    c.path(hero, 3.3, 0.6, [(4, 0, 0)])
    c.wiggle(stand, 4.75, 0.6, amp=(0, 0, 5), cycles=2)
    return m
