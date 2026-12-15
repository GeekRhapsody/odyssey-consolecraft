"""The rarer consoles: Emerson's Arcadia 2001, the Bally Astrocade, VTech's CreatiVision and V.Smile, Epoch's Super
Cassette Vision, Casio's PV-1000, the Othello Multivision, Funtech's Super A'Can and the Uzebox kit."""
import math

from craft import TABLE, BTN, C, DIAG, DOTS, F, H, LABEL, P, R, STRIPES, T, V, VENTS, WOOD, Model, parts
from systems import card

ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')


def _stir(amp, turns=2):
    """A stick stirred round in circles, growing from rest and dying back to it (a curve for a rotation)."""
    return lambda u: (amp * math.sin(math.pi * u) * math.sin(2 * math.pi * turns * u), 0,
                      amp * math.sin(math.pi * u) * math.cos(2 * math.pi * turns * u))


def _bump(v):
    """A curve out to v and back, smoothly (for a position, a rotation or a scale)."""
    return lambda u: tuple(c * math.sin(math.pi * u) ** 2 for c in v)


def _plus(part, name, cx, y0, y1, cz, r, colour, frac=0.5, **kw):
    """A round thing lying flat, the blocky way: a plus of three boxes that don't overlap (frac: the arms' half width
    as a fraction of r; nearer 1 is rounder)."""
    a = round(r * frac, 2)
    part.box((cx - r, y0, cz - a), (cx + r, y1, cz + a), colour, name=f'{name}_h', **kw)
    part.box((cx - a, y0, cz - r), (cx + a, y1, cz - a), colour, name=f'{name}_n', **kw)
    part.box((cx - a, y0, cz + a), (cx + a, y1, cz + r), colour, name=f'{name}_s', **kw)


@card('arcadia')
def arcadia(mid):
    m = Model(mid, 'Arcadia 2001', TABLE, note='the Arcadia 2001 on its walnut plinth, a controller lying in each bay '
              'and a cartridge standing in its slot; its focused clip hops the two controllers out of their bays in '
              'turn, one rolling over, flips the cartridge out and back in, lights POWER ON and stirs the joysticks')
    shell, floor, wood, dark = '#3A3533', '#4A4544', '#6A5143', '#2A2624'
    silver, champagne, red = '#979892', '#9B957B', '#941322'
    body = m.part('body', (0, 0, 0))
    grain = [WOOD(0, 0, 56, 3, 'base')]
    body.box((-28, 0, -17), (28, 3, 17), wood, name='plinth', front=grain, right=grain, left=grain)
    body.box((-28, 3, -17), (28, 6, 17), shell, name='deck', top=[R(1, 1, 14, 32, floor), R(41, 1, 14, 32, floor)])
    for sx in (-1, 1):
        body.box((sx * 12.02, 6, 16.2), (sx * 28, 6.6, 17), shell, name=f'lip{sx}', rim=False)
        body.box((sx * 12.02, 6, -17), (sx * 28, 9, -14), shell, name=f'wedge{sx}', top=[H(1, 1, 14, dark)])
    # the centre block: its slope up from the front (the grille, the buttons, the silver panel), then the raised back
    # with the cartridge's slot; the slope turned about its top's middle so its front edge comes down to the deck
    ang = math.degrees(math.atan2(4.3, 19.53))
    slope = [VENTS(2, 13, 20, 7, 'base-1.2', period=2, vertical=True),
             BTN(2, 10, '#5A5452', 2), BTN(6, 10, '#5A5452', 2), BTN(10, 10, '#5A5452', 2), BTN(14, 10, '#5A5452', 2),
             R(18, 10, 4, 2, '#5A5452'),
             R(1, 1, 22, 8, silver), F(1, 1, 22, 8, 'base+0.6'), H(3, 3, 4, '#C02828'), H(3, 5, 4, '#E8E8E8'),
             H(3, 7, 4, '#2050B0'), T(9, 3, '2001', dark)]
    body.box((-11.98, 3.75, -3.35), (11.98, 9.75, 16.65), shell, name='slope', rot=(ang, 0, 0),
             origin=(0, 9.75, 6.65), top=slope)
    body.box((-12, 6, -17), (12, 14.6, -3.1), shell, name='raised',
             top=[R(1, 4, 22, 6, '#141212'), H(1, 10, 22, 'base+1')], front=[H(0, 0, 24, 'base+0.5')])
    lamp = parts.light(body, 'lamp', (7.5, 12.6, -17), (8.5, 13.6, -3.1), '#FF3A30')
    cart = parts.cartridge(body, 'cart', (-9.3, 12.6, -12.3), (9.3, 22, -8.3), '#2B282B', label_face='front',
                           label={'bg': '#05598F', 'art': ('#F0B030', '#E8E8F0', '#2A3A70'), 'title': '#F0F0F0'},
                           pivot=(0, 17.3, -10.3))
    # the controllers, keypad end to the back: the silver strip, the keypad's window, the joystick's raised block
    pads, sticks = [], []
    for side, cx in (('l', -20), ('r', 20)):
        pad = m.part(f'pad_{side}', (cx, 6, 1.5))
        keys = [BTN(3 + 3 * i, 5 + 3 * j, '#5E5A50', 2) for i in range(3) for j in range(4)]
        pad.box((cx - 7, 6, -13), (cx + 7, 9.4, 15.9), dark, name=f'pad_{side}_body',
                top=[R(1, 1, 12, 3, silver), R(1, 4, 12, 13, '#161312'), R(2, 4, 10, 13, champagne)] + keys
                + [R(1, -3, 12, 2, '#151210')])
        pad.box((cx - 6, 9.4, 3), (cx + 6, 10, 14.4), dark, name=f'pad_{side}_block',
                top=[C(6, 5.5, 4.6, '#161312'), C(6, 5.5, 3.6, '#B8AE94'), C(6, 5.5, 1.4, 'base')])
        for fx in (cx - 7.5, cx + 7):
            pad.box((fx, 7, -2.7), (fx + 0.5, 8.5, 0.3), red, rim=False, name=f'pad_{side}_fire')
        stick = pad.part(f'stick_{side}', (cx, 10, 8.5))
        stick.box((cx - 0.5, 10, 8), (cx + 0.5, 14, 9), '#2E2922', rim=False, name=f'stick_{side}_shaft')
        stick.box((cx - 0.9, 14, 7.6), (cx + 0.9, 15.2, 9.4), '#2E2922', rim=False, name=f'stick_{side}_knob')
        pads.append(pad)
        sticks.append(stick)

    c = m.clip('focused', 4.6)
    c.squash(body, 0.0, 0.06, 0.3)
    # the pads fill their bays, so they hardly squash (widening, they'd push into the bays' ends) and the first leans
    # only in the air (leaning on the deck, it would dip an edge into it)
    c.hop(pads[0], 0.1, dur=0.8, height=8, squash=0.05)
    c.curve(pads[0], 'rotation', 0.25, 0.39, lambda u: (0, 0, 16 * math.sin(math.pi * u)))
    c.hop(pads[1], 0.5, dur=0.85, height=9, squash=0.05, spin=(0, 0, -360))
    c.pop(cart, 1.35, 1.0, (0, 15, 0), spin=(360, 0, 0))
    c.squash(body, 2.33, 0.1, 0.4)
    c.show(lamp, [(2.45, 4.45)], lamp.out)
    c.curve(sticks[0], 'rotation', 2.6, 1.3, _stir(20))
    c.curve(sticks[1], 'rotation', 2.75, 1.2, lambda u: (0, 0, 22 * math.sin(math.pi * u) * math.sin(6 * math.pi * u)))
    c.wiggle(pads[0], 2.7, 1.0, amp=(0, 0, 3), cycles=3)
    c.wiggle(pads[1], 2.8, 1.0, amp=(3, 0, 0), cycles=3)
    c.hop(pads[0], 3.95, dur=0.5, height=2.5, squash=0.05)
    c.hop(pads[1], 4.0, dur=0.5, height=2.5, squash=0.05)
    return m


@card('astrocade')
def astrocade(mid):
    m = Model(mid, 'Bally Astrocade', TABLE, note='the Bally Astrocade, its walnut sides, its calculator keypad and '
              'its smoked storage bin, a Videocade in its well and the pistol-grip controller beside it; its focused '
              'clip twirls the grip\'s knob and pulls its trigger with a kick, presses EJECT so the Videocade springs '
              'out in a flip and drops back, and plays the knob like a paddle')
    wood, black, deck, smoked, gold = '#5A3B24', '#2E2E2E', '#323232', '#2A2522', '#C9B570'
    plate, key = '#CABBA0', '#575558'
    body = m.part('body', (0, 0, 0))
    body.box((-24.5, 0, -17.5), (24.5, 1, 17.5), black, name='plinth')
    body.box((-25.5, 1, -18.5), (25.5, 5, 18.5), wood, name='lower', top=[H(0, 36, 51, gold)],
             front=[WOOD(0, 0, 51, 4, 'base'), H(0, 0, 51, gold)], right=[WOOD(0, 0, 37, 4, 'base')],
             left=[WOOD(0, 0, 37, 4, 'base')])
    # the deck sloping up from the walnut band to the bin; a filler under its back half so the slope can stay thin
    ang = 21.3
    body.box((-25.48, 5.02, -1.57), (25.48, 8.8, 7), wood, name='filler', right=[WOOD(0, 0, 9, 4, 'base')],
             left=[WOOD(0, 0, 9, 4, 'base')])
    keypad = [R(10 + 2 * i, 6 + 2 * j, 1, 1, key) for i in range(4) for j in range(6)]
    body.box((-25.46, 8.815 - 3.8, 8.215 - 10.5), (25.46, 8.815, 8.215 + 10.5), deck, name='deck',
             rot=(ang, 0, 0), origin=(0, 8.815, 8.215),
             top=[R(0, 0, 2, 21, wood), R(49, 0, 2, 21, wood), V(2, 0, 21, gold), V(48, 0, 21, gold),
                  R(9, 5, 9, 13, plate)] + keypad + [R(21, 6, 15, 11, '#121212'), H(21, 6, 15, '#4A4A4A'),
                                                     R(22, 18, 3, 1, key)],
             right=[WOOD(0, 0, 21, 4, 'base')], left=[WOOD(0, 0, 21, 4, 'base')])
    bin_top = [R(2, 3, 47, 14, smoked), DIAG(6, 15, 9, 'base+1.2'), DIAG(8, 15, 7, 'base+0.6'), R(0, 0, 2, 17, wood),
               R(49, 0, 2, 17, wood), V(2, 0, 17, gold), V(48, 0, 17, gold)]
    body.box((-25.5, 5, -18.5), (25.5, 16.5, -1.567), black, name='bin', top=bin_top,
             front=[R(2, 0, 47, 4, smoked), R(29, 1, 8, 2, '#C8C8C8'), R(37, 1, 6, 2, '#C03030'),
                    R(0, 0, 2, 12, wood), R(49, 0, 2, 12, wood), V(2, 0, 12, gold), V(48, 0, 12, gold)],
             right=[WOOD(0, 0, 17, 12, 'base'), H(0, 0, 17, gold)], left=[WOOD(0, 0, 17, 12, 'base')])
    # the Videocade in its well and EJECT, both lying on the slope (parts turned as the deck is)
    s_dir = (-math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    pz, py = 17.997 + 9.5 * s_dir[0], 5.001 + 9.5 * s_dir[1]
    cart = body.part('cart', (3.04, py, pz), rot=(ang, 0, 0))
    cart.box((3.04 - 6.75, py + 0.02, pz - 4.3), (3.04 + 6.75, py + 1.77, pz + 4.3), '#312F32', name='videocade',
             top=[LABEL(1, 1, 12, 7, bg='#E4D4BA', art=('#2050A0', '#F0C030', '#C03030'), title='#202020')])
    ez, ey = 17.997 + 3.1 * s_dir[0], 5.001 + 3.1 * s_dir[1]
    eject = body.part('eject', (5.94, ey, ez), rot=(ang, 0, 0))
    eject.box((4.1, ey + 0.02, ez - 0.65), (7.8, ey + 0.5, ez + 0.65), '#6A686C', rim=False, name='eject_key')
    # the pistol grip standing at the right, turned so its profile faces the viewer
    grip = m.part('grip', (31, 0, 9), rot=(0, -62, 0))
    side = [VENTS(1, 2, 3, 8, 'base+0.8', period=2, vertical=False)]
    grip.box((29, 0.4, 6), (33, 11.6, 10.5), '#262628', name='handle', right=side, left=side, rot=(-9, 0, 0),
             origin=(31, 0, 8.2))
    grip.box((28.8, 11.4, 5.6), (33.2, 16.4, 15.6), '#262628', name='head', right=[H(1, 1, 8, 'base+1'),
                                                                                    R(7, 2, 2, 2, '#3A3A3C')],
             left=[H(1, 1, 8, 'base+1')], top=[C(2.5, 5.2, 1.8, '#3A3A3A')])
    trigger = grip.part('trigger', (31, 11.4, 13.6))
    trigger.box((30.3, 8.6, 12.4), (31.7, 11.4, 13.8), '#4A4A4E', rim=False, name='trigger_blade')
    knob = grip.part('knob', (31, 16.4, 10.8))
    knob.box((30.5, 16.4, 10.3), (31.5, 17, 11.3), '#2A2A2A', rim=False, name='knob_shaft')
    knob.box((29.6, 17, 9.4), (32.4, 19.4, 12.2), '#A36732', name='knob_cap',
             front=[V(0, 0, 2, 'base+1'), V(2, 0, 2, 'base-1')], top=[P(1, 1, 'base+1.5')])
    normal = (0, -math.cos(math.radians(ang)), -math.sin(math.radians(ang)))

    c = m.clip('focused', 4.8)
    c.turn(knob, 0.05, 0.65, (0, 360, 0), ease='out_back')
    c.press(trigger, 0.75, depth=0.7, axis=(0, 0, -1), dur=0.22)
    c.curve(grip, 'rotation', 0.78, 0.45, lambda u: (-14 * math.sin(math.pi * u) * (1 - u), 0, 0))
    c.press(eject, 1.15, depth=0.4, axis=normal)
    c.pop(cart, 1.28, 1.1, (0, 12, 2), spin=(360, 0, 0))
    c.squash(body, 2.36, 0.09, 0.4)
    c.curve(knob, 'rotation', 2.6, 1.3, lambda u: (0, 160 * math.sin(math.pi * u) * math.sin(3 * math.pi * u), 0))
    for t in (2.8, 3.2, 3.6):
        c.press(trigger, t, depth=0.6, axis=(0, 0, -1), dur=0.18)
        c.curve(grip, 'rotation', t + 0.03, 0.3, lambda u: (-7 * math.sin(math.pi * u) * (1 - u), 0, 0))
    c.hop(grip, 4.0, dur=0.55, height=3, squash=0.15)
    return m


@card('crvision')
def creativision(mid):
    m = Model(mid, 'CreatiVision', TABLE, note='the CreatiVision, black with its woodgrain ends, its two controllers '
              'docked in front as one keyboard and a cartridge in its right end; its focused clip slides ON, shoves '
              'the cartridge out and back in, springs the two controllers up to clap together over the middle and '
              'twirls their joysticks')
    case, top, deep, wood, cream, tan = '#2E2E2D', '#3E3E3C', '#222222', '#7D5C31', '#EECD9A', '#B17C53'
    body = m.part('body', (0, 0, 0))
    body.box((-27.98, 0, -18.98), (27.98, 6.8, 18.98), case, name='base',
             top=[R(1, 21, 26, 16, deep), R(29, 21, 26, 16, deep)], front=[H(0, 1, 56, 'base-0.6')])
    body.box((-26.3, 6.8, 17.3), (26.3, 7.5, 18.98), case, name='front_wall')
    body.box((-27.98, 6.8, -18.98), (27.98, 11.9, 2), top, name='deck',
             top=[VENTS(6, 1, 44, 2, 'base-1.4', period=2, vertical=True), R(4, 6, 5, 2, '#141414'),
                  R(10, 6, 3, 2, '#5A5A58'), T(14, 8, 'CREATIVISION', 'base+1.2', tiny=True),
                  STRIPES(48, 6, 5, ['#E03030', '#F09030', '#F0D040', '#40A040', '#3060D0'])],
             front=[R(16, 1, 3, 2, '#101010'), R(37, 1, 3, 2, '#101010')])
    body.box((-0.5, 6.8, 2), (0.5, 7.8, 17.3), case, name='divider')
    for sx in (-1, 1):
        grain = [WOOD(0, 0, 35, 10, 'base')]
        body.box((sx * 26.3, 0.7, -17.3), (sx * 28, 10.9, 17.3), wood, name=f'end{sx}', right=grain, left=grain)
        for sz in (-1, 1):
            body.box((sx * 26.3, 0, sz * 17.3), (sx * 28, 12.02, sz * 19), deep, name=f'post{sx}{sz}')
    body.box((28, 1.2, -6), (29, 4.1, 6), deep, name='slot', right=[R(1, 1, 10, 1, '#0A0A0A')])
    switch = body.part('switch', (-22.5, 11.9, -11.75))
    switch.box((-23, 11.9, -12.25), (-22, 12.6, -11.25), '#8A8A88', rim=False, name='switch_knob')
    cart = body.part('cart', (25, 2.7, 0))
    cart.box((16.8, 1.6, -5.6), (34.1, 3.8, 5.6), '#202022', name='cart_shell',
             top=[LABEL(8, 1, 9, 9, bg='#F0E0C0', art=('#C03060', '#F0D040', '#3050A0'))], right=[H(1, 1, 9, 'base+1')])
    pads, knobs = [], []
    for sx, side in ((-1, 'l'), (1, 'r')):
        outer, inner = sx * 26.1, sx * 0.6
        pad = body.part(f'pad_{side}', (outer, 6.8, 9.65))   # docked: they go with the console as it squashes and hops
        x0 = min(outer, inner)
        pad.box((x0, 6.8, 3.85), (x0 + 25.5, 10.9, 15.45), case, name=f'pad_{side}_body',
                top=[C(4.4 if sx < 0 else 21.1, 6, 3.2, deep), C(4.4 if sx < 0 else 21.1, 6, 2.4, '#4A4A48')])
        keys = []
        for j in range(4):
            for i in range(6):
                special = j == 0 or (i == 0 if sx < 0 else i == 5)
                keys.append(BTN(3 * i, 1 + 2 * j, cream if special else tan, 2))
        wx = -18.6 if sx < 0 else 1.6
        pad.box((wx, 10.9, 4.7), (wx + 17, 11.3, 14.6), '#3A3A38', name=f'pad_{side}_window', top=keys, rim=False)
        fx = outer - sx * 11.6
        pad.box((min(fx, fx - sx * 2.7), 8, 15.45), (max(fx, fx - sx * 2.7), 9.4, 15.9), '#B02A2A', rim=False,
                name=f'pad_{side}_fire')
        kx = outer - sx * 4.4
        knob = pad.part(f'knob_{side}', (kx, 10.9, 9.65))
        knob.box((kx - 1.1, 10.9, 8.55), (kx + 1.1, 12.9, 10.75), '#2A2A2A', rim=False, name=f'knob_{side}_post')
        knob.box((kx - 1.3, 12.9, 8.35), (kx + 1.3, 13.5, 10.95), '#8E8E8E', rim=False, name=f'knob_{side}_ring',
                 top=[R(1, 1, 1, 1, '#2A2A2A')])
        pads.append(pad)
        knobs.append(knob)

    c = m.clip('focused', 4.8)
    c.tween(switch, 'position', 0.1, 0.15, (1.4, 0, 0))
    c.tween(switch, 'position', 4.5, 0.15, (-1.4, 0, 0))
    c.slide(cart, 0.35, 1.0, (7, 0, 0), hold=0.15, ease_back='in')
    c.squash(body, 1.35, 0.06, 0.3)
    for k, sx in enumerate((-1, 1)):
        c.curve(pads[k], 'rotation', 1.6, 1.0, _bump((0, 0, -sx * 38)))
        # in towards the middle only as they turn up, so their inner ends meet over it and never pass through each other
        c.curve(pads[k], 'position', 1.6, 1.0, lambda u, sx=sx: (-sx * 5.6 * math.sin(math.pi * u) ** 4,
                                                                 5 * math.sin(math.pi * u) ** 2, 0))
        # landing flattened but not widened: their inner ends come down right beside each other and the divider
        c.curve(pads[k], 'scale', 2.58, 0.35, lambda u: (0, -0.14 * math.cos(3 * math.pi * u) * (1 - u) ** 1.5, 0))
        c.turn(knobs[k], 2.9 + 0.1 * k, 0.7, (0, -sx * 360, 0))
    c.hop(body, 3.85, dur=0.6, height=2, squash=0.12)
    return m


@card('scv')
def super_cassette_vision(mid):
    m = Model(mid, 'Super Cassette Vision', TABLE, note='the Super Cassette Vision, light grey, its black panel and '
              'keypad, a cartridge in its slot and the smoked flap over its front; its focused clip slides POWER, '
              'swings the flap open so the two controllers inside hop up for a look, snaps it shut, and spins the '
              'cartridge out and back')
    case, panel, green, smoked = '#D1D1CF', '#101211', '#6EA843', '#2A2B2D'
    frame, key, pad_c, orange = '#E2E2E0', '#5E5E5C', '#DADADA', '#D87936'
    body = m.part('body', (0, 0, 0))
    keypad = [BTN(42 + 3 * i, 12 + 3 * j, key, 2) for i in range(3) for j in range(4)]
    body.box((-28, 0, -19.5), (28, 8.6, 4), case, name='back',
             top=[VENTS(4, 1, 48, 8, 'base-1', period=2, vertical=True), R(0, 10, 56, 13, panel),
                  H(0, 10, 56, green), R(4, 14, 16, 8, frame), R(5, 15, 14, 6, '#202020'), H(5, 18, 14, '#3A3A3A'),
                  R(30, 12, 6, 2, '#2A2A2A'), R(31, 16, 3, 1, key), R(31, 19, 3, 1, key)] + keypad,
             right=[H(0, 6, 24, 'base-1')], front=[R(8, 3, 6, 2, '#3A3A3A'), R(42, 3, 6, 2, '#3A3A3A')])
    body.box((-26.1, 0, 4), (26.1, 0.4, 18), case, name='floor', top=[R(2, 1, 22, 12, 'base-0.8'),
                                                                       R(28, 1, 22, 12, 'base-0.8')])
    body.box((-28, 0, 18), (28, 3.7, 19.5), case, name='lip', front=[H(0, 1, 56, 'base-1')])
    # the compartment's side walls under the sloping flap: two fillers and a thin wall turned to the flap's slope
    ang = math.degrees(math.atan2(4.9, 14))
    for sx in (-1, 1):
        body.box((sx * 26.1, 0, 4), (sx * 28, 6, 11), case, name=f'fill_a{sx}', right=[H(0, 3, 7, 'base-1')])
        body.box((sx * 26.1, 0, 11), (sx * 28, 3.7, 18), case, name=f'fill_b{sx}', right=[H(0, 3, 7, 'base-1')])
        body.box((sx * 26.12, 8.6 - 2.5, 4), (sx * 27.98, 8.6, 4 + 14.83), case, name=f'wall{sx}',
                 rot=(ang, 0, 0), origin=(sx * 27, 8.6, 4))
    flap = body.part('flap', (0, 8.6, 4), rot=(ang, 0, 0))
    flap.box((-28, 8.6, 4), (28, 9.04, 18.83), smoked, name='flap_glass',
             top=[DIAG(4, 12, 10, 'base+1.2'), DIAG(7, 12, 8, 'base+0.6'), H(0, 0, 56, 'base-0.8')])
    switch = body.part('switch', (3.5, 8.6, -6.6))
    switch.box((2.8, 8.6, -7.1), (4.2, 9.2, -6.1), '#E0E0E0', rim=False, name='switch_knob')
    cart = parts.cartridge(body, 'cart', (-22.8, 3.1, -2.95), (-8.8, 15.2, 0.35), '#2C2C30', label_face='front',
                           label={'bg': '#F0E4C8', 'art': ('#60B0F0', '#F06030', '#2A8A40'), 'title': '#202020'})
    pads = []
    for sx, band in ((-1, '#8A5A30'), (1, '#3060B0')):
        cx = sx * 12.9
        pad = m.part(f'pad{sx}', (cx, 0.4, 10.1))
        caps = [R(14, 0, 4, 3, orange), R(14, 8, 4, 3, orange)] if sx < 0 else [R(0, 0, 4, 3, orange),
                                                                                R(0, 8, 4, 3, orange)]
        boss, band_x, stick_x = (5, 10, cx - 4) if sx < 0 else (13, 6, cx + 4)
        pad.box((cx - 9, 0.4, 4.4), (cx + 9, 3.7, 15.8), pad_c, name=f'pad{sx}_body',
                top=caps + [C(boss, 5.5, 2.4, '#B8B8B8'), R(band_x, 0, 2, 11, band)])
        pad.box((stick_x - 0.5, 3.7, 9.6), (stick_x + 0.5, 4.4, 10.6), '#474948', rim=False, name=f'pad{sx}_stick')
        pads.append(pad)

    c = m.clip('focused', 4.8)
    c.tween(switch, 'position', 0.05, 0.15, (1.7, 0, 0))
    c.tween(switch, 'position', 4.55, 0.15, (-1.7, 0, 0))
    c.swing(flap, 0.3, 2.0, (-110, 0, 0), hold=0.9)
    # squashing less than the usual hop: widening, they'd push into the compartment's back wall as they land
    c.hop(pads[0], 0.8, dur=0.75, height=6, squash=0.16, lean=(0, 0, 12))
    c.hop(pads[1], 1.05, dur=0.75, height=6, squash=0.16, lean=(0, 0, -12))
    c.squash(body, 2.3, 0.08, 0.35)
    c.pop(cart, 2.6, 1.0, (0, 13, 0), spin=(0, 360, 0))
    c.squash(body, 3.6, 0.1, 0.4)
    c.wiggle(body, 4.0, 0.6, amp=(0, 0, 3), cycles=2)
    return m


@card('pv1000')
def pv1000(mid):
    m = Model(mid, 'PV-1000', TABLE, note='the navy PV-1000, its game pack standing in the slot behind the raised '
              'deck, and its TJ-1 joystick with the tall ribbed stick; its focused clip lights POWER, stirs the stick '
              'round in big circles and fires its red button, pops the game pack out in a spin, and sends the TJ-1 '
              'hopping round on the spot')
    case, joy, aqua, plate = '#3E5277', '#25324F', '#69C0B7', '#D3D3CF'
    body = m.part('body', (0, 0, 0))
    body.box((-28, 0, -24), (28, 6.6, 10.4), case, name='slab',
             top=[T(36, 23, 'CASIO', plate), T(28, 29, 'PV-1000', aqua), T(42, 12, 'POWER', 'base-1', tiny=True)],
             front=[R(23, 2, 10, 3, '#1A2440'), C(25.5, 3.5, 1.1, '#0A0A10'), C(30.5, 3.5, 1.1, '#0A0A10')],
             right=[R(17, 2, 7, 3, '#141416'), R(18, 2, 3, 3, '#4D5E7E')])
    ribs = lambda w, d: [VENTS(0, 1, w, d - 1, 'base-1.2', period=2)]
    body.box((-11, 6.6, -14.7), (11, 9.65, -10.7), case, name='deck_a',
             top=[R(1, 0, 20, 4, '#101418'), H(1, 0, 20, '#9AA4B0')])
    body.box((-8.5, 6.6, -10.7), (8.5, 9.65, -6.7), case, name='deck_b', top=[R(0, 0, 17, 2, '#101418')])
    body.box((-5, 6.6, -6.7), (5, 9.65, -3.1), case, name='deck_c')
    body.box((-11, 6.6, -24), (11, 9.65, -14.7), case, name='back', top=ribs(22, 9))
    for sx in (-1, 1):
        body.box((sx * 11, 6.6, -24), (sx * 16, 8.6, -14.7), case, name=f'cove_a{sx}', top=ribs(5, 9))
        body.box((sx * 16, 6.6, -24), (sx * 21, 7.3, -14.7), case, name=f'cove_b{sx}', top=ribs(5, 9))
    lamp = parts.light(body, 'lamp', (21, 6.6, -14), (22.2, 6.6, -13), '#FF3040', face='top')
    cart = body.part('pack', (0, 3, -12.4))
    cart.box((-10.25, 3, -13.95), (10.25, 16, -10.85), '#0E2556', name='pack_shell',
             front=[LABEL(2, 1, 17, 5, bg='#2E64DA', art=('#F0E070', '#F04040', '#20A060'), title='#F0F0F0')],
             top=[VENTS(1, 'c', 19, 1, 'base-1.2', period=2, vertical=True)])
    # the TJ-1: its base (a half disc at the stick's end), the ribbed stick on its collar and the red button
    sx, sz = -15, 26
    tj = m.part('tj1', (sx, 0, sz), rot=(0, -20, 0))
    side = [VENTS(0, 1, 30, 4, 'base+0.5', period=2, vertical=True)]
    tj.box((sx - 6.3, 0, sz - 13), (sx + 6.3, 5.4, sz), joy, name='tj_base', right=side, left=side,
           top=[BTN(4, 3, '#4D5E7E', 2), BTN(7, 3, '#4D5E7E', 2), R(3, 0, 7, 2, plate)])
    tj.box((sx - 5, 0, sz), (sx + 5, 5.4, sz + 4), joy, name='tj_nose_a', front=side)
    tj.box((sx - 3, 0, sz + 4), (sx + 3, 5.4, sz + 6.3), joy, name='tj_nose_b')
    tj.box((sx - 4.6, 5.4, sz - 4.6), (sx + 4.6, 6, sz + 4.6), joy, name='tj_collar_a')
    tj.box((sx - 3.4, 6, sz - 3.4), (sx + 3.4, 6.9, sz + 3.4), joy, name='tj_collar_b')
    stick = tj.part('stick', (sx, 6.9, sz))
    ribbed = [VENTS(0, 1, 5, 14, 'base-1', period=2)]
    stick.box((sx - 2.3, 6.9, sz - 2.3), (sx + 2.3, 21.6, sz + 2.3), joy, name='stick_grip', front=ribbed,
              right=ribbed, left=ribbed, back=ribbed)
    fire = stick.part('fire', (sx, 21.6, sz))
    fire.box((sx - 1.45, 21.6, sz - 1.45), (sx + 1.45, 22.5, sz + 1.45), '#BE303E', name='fire_cap',
             top=[P(0, 0, 'base+1.5')])

    c = m.clip('focused', 4.6)
    c.show(lamp, [(0.15, 4.45)], lamp.out)
    # the grip is wide: it rides up a little as it tips, or its low edge would sink right through the collar
    c.curve(stick, 'rotation', 0.1, 1.4, _stir(24))
    c.curve(stick, 'position', 0.1, 1.4, lambda u: (0, 0.6 * math.sin(math.pi * u), 0))
    c.wiggle(tj, 0.3, 1.2, amp=(3, 0, 3), cycles=2)
    for t in (1.55, 1.85):
        c.press(fire, t, depth=0.5, dur=0.18)
        c.hop(tj, t + 0.04, dur=0.3, height=1.2, squash=0.12)
    c.pop(cart, 2.2, 1.0, (0, 13, 0))
    c.turn(cart, 2.3, 0.8, (0, 360, 0))   # only once it's up out of the slot, clear of the deck in front of it
    c.squash(body, 3.2, 0.09, 0.4)
    c.hop(tj, 3.35, dur=0.85, height=5, squash=0.12, spin=(0, 360, 0))   # widening more, it would reach the console
    c.wiggle(stick, 4.1, 0.5, amp=(10, 0, 0), cycles=2)
    return m


@card('multivision')
def othello_multivision(mid):
    m = Model(mid, 'Othello Multivision', TABLE, note='the cream Othello Multivision on its navy base, its maroon '
              'keys A to H and 1 to 8, its little joystick and an SG-1000 cartridge standing in its slot; its '
              'focused clip runs a ripple of presses along A to H, flips an Othello disc up out of the board black, '
              'white and black again, hops the cartridge and ripples back')
    cream, navy, maroon, stick_c = '#E7E7DD', '#393F4F', '#813236', '#204360'
    body = m.part('body', (0, 0, 0))
    body.box((-28, 0, -16.6), (28, 2.6, 16.6), navy, name='base')
    top = [C(7, 4.5, 2.6, '#141416'), C(12, 4.5, 2.9, navy), C(12, 4.5, 2.3, '#FFFFFF'),
           R(18, 2, 19, 5, '#0A0B0C'), H(18, 2, 19, '#3A3C40'),
           VENTS(40, 1, 12, 5, 'base-1.5', period=2, vertical=True),
           R(4, 10, 48, 21, 'base-0.5'), H(4, 10, 48, 'base-1.3'), R(6, 12, 35, 15, 'base-0.2'),
           R(41, 12, 9, 5, 'base-0.2'), R(41, 18, 9, 9, 'base-0.2'), P(45, 19, maroon), P(45, 25, maroon),
           P(42, 22, maroon), P(48, 22, maroon), T(4, 27, 'TSUKUDA', 'base-1', tiny=True)]
    body.box((-27.8, 2.6, -16.4), (27.8, 8.5, 16.4), cream, name='shell', top=top,
             front=[T('c', 1, 'OTHELLO', navy)], right=[H(0, 5, 33, 'base-0.8')])
    keys = []
    for k, ch in enumerate('ABCDEFGH'):
        x = -15.8 + 3.25 * k
        key = body.part(f'key_{ch}', (x, 8.5, -1.1))
        key.box((x - 1.15, 8.5, -2.47), (x + 1.15, 9.2, 0.2), maroon, rim=False, name=f'key_{ch}_cap',
                top=[P(0, 0, 'base+1.2')])
        keys.append(key)
        body.box((x - 1.15, 8.5, 1.0), (x + 1.15, 9.2, 3.8), maroon, rim=False, name=f'key_{k + 1}',
                 top=[P(0, 0, 'base+1.2')])
    for name, x0, x1, z0, z1 in (('0', -20.15, -17.85, -2.47, 2.45), ('9', 9.05, 11.35, -2.47, 2.45),
                                 ('s1', -15.8, -6.8, 6.1, 8.2), ('s2', -2.6, 6.2, 6.1, 8.2),
                                 ('pause', 14.6, 20.4, -2.4, -0.7)):
        body.box((x0, 8.5, z0), (x1, 9.2, z1), maroon, rim=False, name=f'key_{name}', top=[H(0, 0, 9, 'base+1')])
    # the dome stays on the shell as the stick wobbles: tipped with it, its edges would sink into the shell
    body.box((15.1, 8.5, 2.9), (20.5, 9.8, 8.3), stick_c, name='joy_dome', top=[F(0, 0, 5, 5, 'base-0.8')])
    joy = body.part('joy', (17.8, 8.5, 5.6))
    joy.box((17.1, 9.8, 4.9), (18.5, 12.2, 6.3), stick_c, rim=False, name='joy_stick')
    joy.box((16.75, 12.2, 4.55), (18.85, 14.1, 6.65), '#141416', rim=False, name='joy_ball',
            top=[P(0, 0, '#4A4A50')])
    cart = body.part('cart', (0, 3, -12))
    cart.box((-8.8, 3, -14), (8.8, 20, -10), '#202022', name='cart_shell',
             front=[LABEL(1, 1, 16, 10, bg='#F0F0F0', art=('#30A050', '#F0F0F0', '#141414'), title='#C02020')],
             top=[VENTS(1, 'c', 16, 1, 'base-1.2', period=2, vertical=True)])
    # an Othello disc waiting inside the board, under the logo's discs: black on top, white underneath
    disc = body.part('disc', (-18.5, 5.3, -11.5))
    _plus(disc, 'disc_w', -18.5, 5.0, 5.3, -11.5, 2.6, '#F4F4EE', rim=False, flat=ALL)
    _plus(disc, 'disc_b', -18.5, 5.3, 5.6, -11.5, 2.6, '#18181C', rim=False, flat=ALL)

    c = m.clip('focused', 4.8)
    for k, key in enumerate(keys):
        c.press(key, 0.05 + 0.1 * k, depth=0.45, dur=0.22)
    c.pop(disc, 0.9, 1.4, (0, 15, 0), spin=(720, 0, 0))
    c.wiggle(joy, 1.0, 1.2, amp=(18, 0, 18), cycles=2.5)
    c.pop(cart, 2.5, 0.9, (0, 9, 0), spin=(0, 360, 0))
    c.squash(body, 3.4, 0.08, 0.35)
    for k, key in enumerate(reversed(keys)):
        c.press(key, 3.6 + 0.07 * k, depth=0.45, dur=0.2)
    return m


@card('supracan')
def super_acan(mid):
    m = Model(mid, "Super A'Can", TABLE, note="the charcoal Super A'Can, a cartridge standing in its slot, and its "
              'controller with the lavender D-pad and four coloured buttons; its focused clip presses EJECT and the '
              'cartridge shoots up in a spin and drops home, slides POWER on, drums the four buttons and hops the '
              'pad round')
    case, flap, pad_c, panel_c, lavender = '#555657', '#4F5051', '#47494A', '#626463', '#8585BF'
    body = m.part('body', (0, 0, 0))
    body.box((-15.8, 0, -20), (15.8, 9.5, 20), case, name='shell',
             top=[T(13, 32, "A'CAN", lavender), H(3, 39, 26, 'base-0.8')],
             right=[H(0, 2, 40, 'base-1')], front=[H(1, 1, 30, 'base-1')])
    body.box((-13.9, 9.5, -17), (13.9, 10.2, 0.1), case, name='housing',
             top=[R(4, 8, 20, 4, flap), V(2, 7, 5, 'base+1'), V(25, 7, 5, 'base+1'),
                  VENTS(3, 0, 22, 1, 'base-1.2', period=2, vertical=True)])
    body.box((-11.7, 9.5, 0.1), (11.7, 9.9, 9), panel_c, name='panel',
             top=[R(2, 3, 5, 4, '#2C2C2C')])
    body.box((-11, 0, 20), (11, 5.1, 21.1), case, name='tunnel',
             front=[R(4, 1, 4, 2, '#141416'), R(14, 1, 4, 2, '#141416')])
    for sx in (-1, 1):
        body.box((sx * 15.8, 2, -17), (sx * 18.1, 7.8, 0.1), case, name=f'side{sx}',
                 right=[R(2, 1, 13, 4, '#141416'), H(3, 3, 11, '#B89A54')])
    lamp = parts.light(body, 'lamp', (-13.4, 9.5, 4.6), (-12.6, 9.5, 6), '#FF3A2C', face='top')
    power = body.part('power', (-8.5, 9.9, 5.2))
    power.box((-9.6, 9.9, 4.2), (-7.6, 10.4, 6.2), '#2A2A2A', rim=False, name='power_knob')
    eject = body.part('eject', (0.2, 9.9, 5.2))
    eject.box((-3.6, 9.9, 2.9), (4, 10.27, 7.5), '#6E7070', rim=False, name='eject_key', top=[H(0, 0, 8, 'base+1')])
    body.box((5.8, 9.9, 2.9), (10, 10.27, 7.5), '#6E7070', rim=False, name='reset_key')
    cart = body.part('cart', (0, 1.8, -7.3))
    cart.box((-10.1, 1.8, -9), (10.1, 17, -5.6), '#2D5056', name='cart_shell',
             front=[LABEL(2, 1, 16, 6, bg='#E8E0C8', art=('#7040A0', '#F0B020', '#20A070'), title='#202020')],
             top=[VENTS(1, 'c', 18, 1, 'base-1.2', period=2, vertical=True)])
    # the controller lying in front, its cable end towards the console
    pad = m.part('pad', (-9, 0, 31), rot=(0, 12, 0))
    px, pz = -9, 31
    pad.box((px - 6, 0, pz - 4.4), (px + 6, 3.4, pz + 4.4), pad_c, name='pad_middle',
            top=[R(0, 1, 12, 3, '#5A5C5D'), T('c', 1, 'ACAN', lavender, tiny=True), R(3, 6, 2, 1, '#2C2C2C'),
                 R(7, 6, 2, 1, '#2C2C2C')])
    for sx in (-1, 1):
        pad.box((px + sx * 6, 0, pz - 5.6), (px + sx * 11.9, 3.7, pz + 5.6), pad_c, name=f'pad_lobe{sx}')
        pad.box((px + sx * 7, 2.2, pz - 6.3), (px + sx * 11, 3.5, pz - 5.6), lavender, rim=False,
                name=f'pad_shoulder{sx}')
    dpad = parts.cross(pad, 'dpad', px - 8.6, 3.7, pz + 0.6, size=4, arm=1.4, h=0.4, colour=lavender)
    buttons = []
    for name, (bx, bz), col in (('y', (8.8, -0.9), '#B8393B'), ('x', (7, 0.8), '#48BD72'),
                                ('b', (10.6, 0.8), '#FEE04B'), ('a', (8.8, 2.5), '#375EAE')):
        b = parts.button(pad, f'btn_{name}', (px + bx - 0.8, 3.7, pz + bz - 0.8), (px + bx + 0.8, 4.1, pz + bz + 0.8),
                         col, top=[P(0, 0, 'base+1.5')])
        buttons.append(b)

    c = m.clip('focused', 4.6)
    c.press(eject, 0.0, depth=0.3, dur=0.2)
    c.pop(cart, 0.12, 1.05, (0, 15, 0), spin=(0, 360, 0))
    c.squash(body, 1.17, 0.1, 0.4)
    c.tween(power, 'position', 1.3, 0.15, (2.2, 0, 0))
    c.tween(power, 'position', 4.4, 0.15, (-2.2, 0, 0))
    c.show(lamp, [(1.4, 4.45)], lamp.out)
    for k, b in enumerate(buttons * 2):
        c.press(b, 1.6 + 0.16 * k, depth=0.35, dur=0.14)
    c.curve(dpad, 'rotation', 1.6, 1.3, lambda u: (10 * math.sin(4 * math.pi * u), 0, 10 * math.sin(2 * math.pi * u)))
    c.wiggle(pad, 1.7, 1.2, amp=(0, 4, 0), cycles=3)
    c.hop(pad, 3.15, dur=0.85, height=5, squash=0.2, spin=(0, 360, 0))
    # out towards the player while it's in the air, so its lobes clear the console as it turns
    c.curve(pad, 'position', 3.15 + 0.18 * 0.85, 0.5 * 0.85, lambda u: (0, 0, 4 * math.sin(math.pi * u)))
    return m


@card('vsmile')
def vsmile(mid):
    m = Model(mid, 'V.Smile', TABLE, note='the orange V.Smile on its periwinkle feet, its purple lid and a '
              'Smartridge standing in its pocket, with its controller of four coloured buttons and a joystick ball; '
              'its focused clip presses ON, plays the four buttons in a rainbow, stirs the ball, bounces the console '
              'like a jelly and boings the Smartridge up and back')
    orange, band, lid, silver = '#F7931E', '#6E74C0', '#5E2A55', '#C9CBD2'
    body = m.part('body', (0, 0, -6))
    for fx, fz in ((-12.25, 4.85), (12.25, 4.85), (-12.25, -17.2), (12.25, -17.2)):
        body.box((fx - 3.15, 0, fz - 2.3), (fx + 3.15, 2.8, fz + 2.3), band, name='foot')
    wave = [P(x, 2 + (x // 3) % 2, band) for x in range(36)]
    body.box((-17.9, 4.4, -22.6), (17.9, 12.6, 10.6), orange, name='belly',
             front=[R(0, 3, 36, 5, band)] + wave + [C(6.5, 5.5, 0.9, '#2A2A3A'), C(9.5, 5.5, 0.9, '#2A2A3A'),
                                                    T(13, 3, 'VTECH', '#FFFFFF'), R(31, 3, 3, 5, silver)],
             right=[R(0, 3, 9, 5, band)] + [P(x, 2 + (x // 3) % 2, band) for x in range(9)],
             left=[R(24, 3, 9, 5, band)])
    body.box((-16.3, 2.8, -21), (16.3, 14.4, 9), orange, name='core',
             top=[R(9, 28, 15, 2, '#3A2030')],
             front=[R(9, 0, 15, 2, '#3A2030'), R(0, 10, 33, 2, band)])
    body.box((-11.2, 14.4, -20), (11.2, 14.9, -2.15), lid, name='lid',
             top=[DIAG(3, 12, 8, 'base+1'), DIAG(6, 14, 9, 'base+1'), DIAG(10, 15, 8, 'base+1'),
                  T('c', 3, 'SMILE', 'base+2', tiny=True)])
    on = body.part('on', (14.35, 6.65, 10.6))
    on.box((13.55, 5.85, 10.6), (15.15, 7.45, 11.1), '#F8CF2A', rim=False, name='on_key')
    restart = body.part('restart', (-12.95, 14.4, 2.4))
    restart.box((-14.55, 14.4, 0.8), (-11.35, 14.85, 4), '#FE6B3B', rim=False, name='restart_key',
                top=[P(0, 0, 'base+1.5')])
    cart = body.part('cart', (0, 7.7, 7.3))
    cart.box((-6.5, 7.7, 6.25), (6.5, 22.9, 8.35), '#8A80C8', name='cart_shell',
             front=[LABEL(1, 2, 11, 7, bg='#FFFFFF', art=('#40B0E0', '#F8CF2A', '#3BB04E'), title='#D8322E')]
             + [P(x, 0, 'base-1') for x in range(0, 13, 3)])
    # the controller: the round pad with its four toes, the bridge and the joystick's ball on its neck
    pad = m.part('pad', (-8, 0, 22))
    px, pz = -8, 22
    pad.box((px - 8.75, 0, pz - 4.5), (px + 8.75, 3.5, pz + 4.5), band, name='pad_middle',
            top=[C(8.75, 4.5, 4.2, silver), C(8.75, 4.5, 3.2, '#9A8FD8'), BTN(1, 2, '#5A5EA8', 2),
                 BTN(1, 5, '#5A5EA8', 2)])
    pad.box((px - 6, 0, pz - 8.75), (px + 6, 3.4, pz - 4.5), band, name='pad_north')
    pad.box((px - 6, 0, pz + 4.5), (px + 6, 3.4, pz + 8.75), band, name='pad_south')
    toes = []
    for k, (a, col) in enumerate(((126, '#D8322E'), (104, '#F8CF2A'), (80, '#3A63C8'), (58, '#3BB04E'))):
        tx, tz = px + 8 * math.cos(math.radians(a)), pz - 8 * math.sin(math.radians(a))
        pad.box((tx - 1.3, 0, tz - 1.3), (tx + 1.3, 3.6, tz + 1.3), band, name=f'toe{k}', rim=False)
        toes.append(parts.button(pad, f'toe_btn{k}', (tx - 1.1, 3.6, tz - 1.1), (tx + 1.1, 4.1, tz + 1.1), col,
                                 top=[P(0, 0, 'base+1.5')]))
    pad.box((px + 8.75, 0, pz - 1.9), (px + 10.4, 2.8, pz + 1.9), orange, name='bridge')
    _plus(pad, 'joy_base', px + 15.4, 0, 3.6, pz, 5, orange, frac=0.72)
    stick = pad.part('stick', (px + 15.4, 3.6, pz))
    stick.box((px + 14.8, 3.6, pz - 0.6), (px + 16, 8.4, pz + 0.6), '#D0D0D8', rim=False, name='neck')
    stick.box((px + 13.1, 8.4, pz - 2.3), (px + 17.7, 12.4, pz + 2.3), band, name='ball',
              top=[P(1, 1, 'base+1.5'), P(2, 1, 'base+1')], front=[P(1, 1, 'base+1.2')])

    c = m.clip('focused', 4.8)
    c.press(on, 0.0, depth=0.35, axis=(0, 0, -1))
    for k, toe in enumerate(toes):
        c.press(toe, 0.25 + 0.2 * k, depth=0.4, dur=0.2)
    c.curve(stick, 'rotation', 0.6, 1.3, _stir(22))
    c.hop(body, 1.95, dur=0.75, height=3, squash=0.2)   # spreading more as it lands, its belly would reach the pad
    c.pop(cart, 2.5, 0.9, (0, 10, 0))
    c.wiggle(cart, 3.25, 0.6, amp=(0, 0, 14), cycles=2.5)
    c.press(restart, 3.45, depth=0.3)
    c.hop(pad, 3.65, dur=0.6, height=3, squash=0.18, lean=(0, 0, 8))
    return m


@card('uzebox')
def uzebox(mid):
    m = Model(mid, 'Uzebox', TABLE, note="the Uzebox kit's bare red board on its standoffs, its chips, jacks and SD "
              'card, with an SNES-style pad lying in front; its focused clip presses POWER and lights LED1, slides the '
              'SD card out and flips it back in, sets the capacitors bopping in a wave and plays the pad')
    board, black, metal, nylon = '#E8402A', '#1E1E22', '#C9CACC', '#E9E4D2'
    pad_c, white = '#C9C9CB', '#FFFFFF'
    top = 3.07
    body = m.part('body', (0, 0, -8))
    for x, z in ((-14.7, 3.6), (14.7, 3.6), (-14.7, -19.9), (14.7, -19.9)):
        body.box((x - 0.85, 0, z - 0.85), (x + 0.85, 2.56, z + 0.85), nylon, rim=False, name='standoff')
    traces = [H(10, 5, 12, 'base+1.2'), H(1, 25, 3, 'base+1.2'), V(22, 4, 10, 'base+1.2'), V(27, 14, 4, 'base+1.2'),
              DOTS(18, 9, 9, 3, '#E8C070', period=2), DOTS(6, 7, 3, 7, '#E8C070', period=2)]
    body.box((-16, 2.56, -21), (16, top, 4.76), board, name='board',
             top=traces + [T('c', 19, 'UZEBOX', white), C(10.5, 1.5, 0.8, '#E8C070')],
             front=[H(0, 0, 32, 'base+1')])
    port_face = [R(2, 1, 9, 3, '#3A3A40'), DOTS(3, 2, 7, 1, '#101012', period=1)]
    for x0, x1 in ((-15.5, -2.2), (2.4, 15.8)):
        body.box((x0, top, 3.2), (x1, top + 4.8, 10.2), black, name='port', front=port_face,
                 top=[H(1, 1, 11, 'base+1')])
    led = body.part('led', (0.35, top, 3.86))
    led.box((-0.45, top, 3.06), (1.15, top + 2.56, 4.66), '#2F6E38', rim=False, name='led1',
            top=[P(0, 0, 'base+1.5')])
    lit = body.part('lit')
    lit.box((3.0, top + 0.1, 5.0), (4.8, top + 2.76, 6.8), '#5BE36B', rim=False, flat=ALL, name='led1_lit')
    mcu_top = [DOTS(0, 0, 17, 1, '#C9CACC', period=2), DOTS(0, -1, 17, 1, '#C9CACC', period=2),
               C(1.5, 2.5, 0.7, '#3A3A40'), T(4, 2, 'UZE', '#5A5A60', tiny=True)]
    body.box((-10.2, top, -7.9), (6.9, top + 1.34, -2.8), black, name='mcu', top=mcu_top)
    body.box((-0.9, top, -2.1), (3, top + 1.1, -0.6), metal, name='crystal')
    body.box((-4.3, top, -15.1), (-1.2, top + 0.58, -12.1), black, name='encoder', rim=False)
    body.box((-15, top, -13.3), (-12, top + 1.44, -10.4), black, name='regulator')
    body.box((-15.4, top, -21.4), (-12, top + 3.5, -16.2), black, name='dc_jack', front=[C(1.7, 1.7, 0.9, '#0A0A0A')])
    body.box((-11.9, top, -21.5), (-7.2, top + 3.84, -16), black, name='svideo', back=[C(2.4, 1.9, 1.2, '#3A3A3A')])
    for x0, x1, col in ((-6.8, -3.2, '#F2C21B'), (-2.8, 0.7, '#D8302A')):
        body.box((x0, top, -20.5), (x1, top + 3.7, -17), col, name='rca')
        body.box((x0 + 0.4, top + 0.5, -23), (x1 - 0.4, top + 3.2, -20.5), metal, name='rca_barrel',
                 back=[C(1.4, 1.35, 0.8, '#202020')])
    body.box((1, top, -21.6), (5.9, top + 2.9, -18.8), '#1F5FBF', name='isp', top=[DOTS(0, 0, 5, 3, metal)])
    body.box((6.3, top, -21.1), (15.6, top + 0.96, -12), metal, name='sd_socket',
             top=[H(1, 1, 7, 'base+1'), H(1, 7, 7, 'base-1')])
    sd = body.part('sd', (10.95, top + 0.6, -18))
    sd.box((7.1, top + 0.25, -23.2), (14.8, top + 0.92, -13), '#2A4FA8', rim=False, name='sd_card',
           top=[R(1, 1, 6, 3, '#FFFFFF'), H(1, 2, 6, '#E04040')], back=[H(0, 0, 8, 'base+1')])
    for name, x in (('reset', -14.2), ('power', 14.3)):
        body.box((x - 0.96, top, -1.96), (x + 0.96, top + 0.8, -0.04), black, rim=False, name=f'{name}_base')
    power = parts.button(body, 'power', (12.9, top + 0.8, -1.6), (15.7, top + 1.3, -0.4), '#3A3A40')
    caps = []
    for k, (x, z, r, h) in enumerate(((-10.05, -11.88, 1, 2.9), (-7.97, -10.5, 1, 2.9), (-5.63, -10.92, 0.96, 2.56),
                                      (2, -15, 0.96, 2.56))):
        cap = body.part(f'cap{k}', (x, top, z))
        cap.box((x - r, top, z - r), (x + r, top + h, z + r), '#20306A', name=f'cap{k}_can',
                top=[R(0, 0, 2, 2, metal)], front=[V(0, 0, 3, '#B8C0E0')])
        caps.append(cap)
    for x, z, r, h in ((-11, -9.32, 1, 2.9), (-5.86, -15.37, 1.34, 2.24), (-1.25, -11.2, 0.9, 2.24)):
        body.box((x - r, top, z - r), (x + r, top + h, z + r), '#20306A', name='cap', top=[R(0, 0, 2, 2, metal)])
    # the pad lying in front of the board, its cable end towards the ports
    px, pz = 0, 18
    pad = m.part('pad', (px, 0, pz))
    pad.box((px - 7, 0, pz - 4.5), (px + 7, 3.4, pz + 4.5), pad_c, name='pad_middle',
            top=[DIAG(4, 6, 3, '#6E6E76'), DIAG(8, 6, 3, '#6E6E76'), R(4, 1, 6, 1, '#8E8E96')])
    for sx in (-1, 1):
        pad.box((px + sx * 7, 0, pz - 6.4), (px + sx * 15, 3.8, pz + 6.4), pad_c, name=f'pad_lobe{sx}',
                top=[C(4, 6.4, 3.6, '#B4B4B8')] if sx < 0 else [C(3.6, 6.4, 3.8, '#B4B4B8')])
        pad.box((px + sx * 15, 0, pz - 4), (px + sx * 15.8, 3.4, pz + 4), pad_c, name=f'pad_end{sx}')
        pad.box((px + sx * 9, 2.2, pz - 7), (px + sx * 13.5, 3.5, pz - 6.4), '#9E9EA4', rim=False,
                name=f'pad_shoulder{sx}')
    dpad = parts.cross(pad, 'dpad', px - 11, 3.8, pz, size=5, arm=1.6, h=0.5, colour=black)
    pad_buttons = []
    for name, (bx, bz), col in (('a', (13, 0), '#D23A36'), ('b', (10.6, 2.4), '#F0C83A'),
                                ('x', (10.6, -2.4), '#3A62C2'), ('y', (8.2, 0), '#3FA35A')):
        pad_buttons.append(parts.button(pad, f'btn_{name}', (px + bx - 1.1, 3.8, pz + bz - 1.1),
                                        (px + bx + 1.1, 4.3, pz + bz + 1.1), col, top=[P(0, 0, 'base+1.5')]))

    c = m.clip('focused', 4.4)
    c.press(power, 0.0, depth=0.35, dur=0.2)
    c.show(lit, [(0.2, 4.25)], (-3.55, 0, -2.04))
    c.hide(led, [(0.2, 4.25)])   # the lit LED takes the dark one's place, rather than standing round it
    c.path(sd, 0.45, 1.5, [(0, 0, -7), (0, 9, -9), (0, 0, -7)])
    c.turn(sd, 0.85, 0.75, (-360, 0, 0))
    c.squash(body, 1.95, 0.05, 0.3)
    for rnd in range(2):
        for k, cap in enumerate(caps):
            c.hop(cap, 2.0 + 0.6 * rnd + 0.12 * k, dur=0.4, height=1.6, squash=0.2)
    for k, b in enumerate(pad_buttons + pad_buttons[:2]):
        c.press(b, 2.1 + 0.2 * k, depth=0.35, dur=0.15)
    c.curve(dpad, 'rotation', 2.1, 1.2, lambda u: (12 * math.sin(4 * math.pi * u), 0, 0))
    c.hop(pad, 3.5, dur=0.6, height=3, squash=0.18)
    return m
