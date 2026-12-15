"""Nintendo's handhelds."""
import math

from craft import TABLE, UPRIGHT, BTN, C, DIAG, DOTS, DPAD, H, P, PICTURE, R, SCREEN, T, V, Model, parts, video
from systems import card

DMG_PAL = ('#0F380F', '#306230', '#8BAC0F', '#9BBC0F')
LCD_INK = '#1E2418'
ALL = ('front', 'back', 'left', 'right', 'top', 'bottom')


def flip_pop(c, part, t0, dur, offset, spin):
    """Out to offset and back, turning by spin (whole turns) while it's up there, clear of what it came out of (pop()
    has it nearly all the way up by 30% of dur, and starts down after 57%). The turn is held once it's done, so the
    part never unwinds in one frame, as pop()'s own spin does at its end."""
    c.pop(part, t0, dur, offset)
    c.turn(part, t0 + 0.3 * dur, 0.35 * dur, spin)


def face_cap(parent, name, cx, cy, z, size, colour, depth=0.6):
    """A round button standing out of a face that looks to +z, a part of its own."""
    s = size / 2
    return parts.button(parent, name, (cx - s, cy - s, z), (cx + s, cy + s, z + depth), colour,
                        front=[BTN(0, 0, 'base', max(1, round(size)))], pivot=(cx, cy, z))


def top_cap(parent, name, cx, y, cz, size, colour, depth=0.5):
    """A round button standing up out of a face that looks up, a part of its own."""
    s = size / 2
    return parts.button(parent, name, (cx - s, y, cz - s), (cx + s, y + depth, cz + s), colour,
                        top=[BTN(0, 0, 'base', max(1, round(size)))])


def flat_pixels(parent, name, rows, pal, x0, z0, y, depth=0.2):
    """A figure lying on a face that looks up (an LCD on a handheld's lower half): one box a pixel, rows running
    towards the viewer (+z) from z0, columns along +x from x0, the boxes from y up to y + depth."""
    part = parent.part(name, (x0 + max(len(r) for r in rows) / 2, y, z0 + len(rows) / 2))
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in pal:
                part.box((x0 + i, y, z0 + j), (x0 + i + 1, y + depth, z0 + j + 1), pal[ch], rim=False,
                         flat=ALL, name=f'{name}_{i}_{j}')
    return part


def rocking(amp, cycles=2):
    """A D-pad rocked from side to side, easing in and out, so it's at rest at both ends."""
    return lambda u: (0, 0, amp * math.sin(math.pi * u) * math.sin(2 * math.pi * cycles * u))


# -- the Game Boy and the Game Boy Color --------------------------------------------------------------------------
def game_boy_body(m, kind):
    """The Game Boy's (kind 'gb', the grey DMG-01) or the Game Boy Color's (kind 'gbc', in Dandelion) shell standing up,
    a cartridge in its back: returns its part, with .dpad, .a, .b, .switch, .lamp, .cart and .hero (a figure on the
    screen), and the Game Boy's .select and .start or the Color's .ir (its infrared port's lamp)."""
    body = m.part('body', (0, 0, 0))
    if kind == 'gb':
        grey, dark, ink = '#C6C3BC', '#5B5A6A', '#2A3A80'
        # the face: the screen's bezel (short enough to leave the name room above the controls), its lamp, the LCD,
        # the name and the speaker's slots
        face = [H(1, 1, 28, 'base-1'),
                R(2, 3, 26, 17, dark), H(4, 4, 22, '#8A2A55'), H(4, 5, 22, ink), P(4, 11, '#3A1010'),
                SCREEN(7, 7, 17, 12, 'lcd', pal=DMG_PAL), T('c', 21, 'GAMEBOY', ink)]
        face += [DIAG(19 + 2 * i, 40, 4, 'base-1.5') for i in range(5)]
        body.box((-15, 6, -5), (15, 48, 5), grey, name='shell', front=face,
                 top=[R(2, 4, 4, 2, 'base-1'), T(8, 3, 'OFF ON', 'base-1.5', tiny=True)])
        # the rounded bottom right corner, in steps
        body.box((-15, 0, -5), (10, 6, 5), grey, name='base')
        body.box((10, 1, -5), (13, 6, 5), grey, name='corner1')
        body.box((13, 3, -5), (15, 6, 5), grey, name='corner2')
        body.dpad = body.part('dpad', (-9.5, 17.5, 5))
        for frm, to in (((-13, 16, 5), (-6, 19, 6)), ((-11, 19, 5), (-8, 21, 6)), ((-11, 14, 5), (-8, 16, 6))):
            body.dpad.box(frm, to, '#2B2B30', rim=False)
        body.b = face_cap(body, 'btn_b', 4.5, 16.5, 5, 3, '#9C2059', depth=1)
        body.a = face_cap(body, 'btn_a', 8.5, 18.5, 5, 3, '#9C2059', depth=1)
        body.select = parts.button(body, 'select', (-5, 9, 5), (-2, 10, 5.6), '#8C8A94', pivot=(-3.5, 9.5, 5))
        body.start = parts.button(body, 'start', (0, 9, 5), (3, 10, 5.6), '#8C8A94', pivot=(1.5, 9.5, 5))
        body.switch = parts.button(body, 'switch', (-13, 48, -1), (-10, 49, 2), '#8C8A94', pivot=(-11, 48, 0))
        body.lamp = parts.light(body, 'lamp', (-11, 36, 0), (-10, 37, 5), '#FF2A2A')
        body.cart = parts.cartridge(body, 'cart', (-12, 30, -4.5), (12, 52, -1.5), '#9A9A9E', label_face='back',
                                    label={'art': ('#203880', '#F0C030', '#3A9A40')})
        # a figure on the screen, standing on its ground
        body.hero = parts.pixels(body, 'hero', 'hero', {'#': DMG_PAL[0]}, -6, 37, 5.0)
        return body
    yellow, bezel, knob = '#F4C41A', '#3A3A44', '#3A3A40'
    rainbow = ('#E8407A', '#8A4AE0', '#30B050', '#F0A020', '#3080E8')
    face = [R(1, 2, 24, 23, bezel), SCREEN(5, 4, 16, 13, 'sky'), P(2, 8, '#401818'), H(9, 26, 8, 'base-0.7'),
            R(8, 36, 3, 1, knob), R(13, 36, 3, 1, knob), DOTS(17, 32, 6, 6, 'base-1.4', period=2)]
    face += [T(3 + 4 * k, 19, ch, rainbow[k]) for k, ch in enumerate('COLOR')]
    body.box((-13, 4, -4.5), (13, 44, 4.5), yellow, name='shell', front=face,
             top=[R(18, 5, 4, 3, '#5A1A2A'), R(2, 5, 5, 2, 'base-1')])
    body.box((-12, 1.5, -4.5), (12, 4, 4.5), yellow, name='base')
    body.box((-10, 0, -4.5), (10, 1.5, 4.5), yellow, name='foot')
    body.dpad = parts.cross(body, 'dpad', -7, 13, 4.5, size=6, h=0.8, colour=knob, flat=False)
    body.b = face_cap(body, 'btn_b', 4, 12.5, 4.5, 3, knob, depth=0.9)
    body.a = face_cap(body, 'btn_a', 8.5, 15.5, 4.5, 3, knob, depth=0.9)
    body.switch = parts.button(body, 'switch', (-11, 44, -1), (-8, 45, 2), '#C89A10', pivot=(-9.5, 44, 0))
    body.lamp = parts.light(body, 'lamp', (-11, 35, 4.5), (-10, 36, 4.5), '#FF2A2A')
    body.ir = parts.light(body, 'ir', (5, 44, 0.5), (9, 44, 3.5), '#FF3060', face='top')
    body.cart = parts.cartridge(body, 'cart', (-10, 30, -4), (10, 48, -1.5), '#34343C', label_face='back',
                                label={'bg': '#F4F0E8', 'art': ('#E05080', '#FFE040', '#30A0E0')})
    body.hero = parts.pixels(body, 'hero', 'hero', {'#': '#E83A3A'}, -6, 35, 4.5)
    return body


@card('gb')
def game_boy(mid):
    m = Model(mid, 'Game Boy', UPRIGHT, note='the grey DMG-01 standing up, a cartridge in its back; its focused clip '
              'pops the cartridge out in a spin and back in, switches on and plays a hop on the dot-matrix screen')
    body = game_boy_body(m, 'gb')
    cart, switch, lamp, hero = body.cart, body.switch, body.lamp, body.hero

    c = m.clip('focused', 4.0)
    c.hop(body, 0.0, dur=0.55, height=4, squash=0.14)
    flip_pop(c, cart, 0.4, 1.0, (0, 20, 0), (0, 360, 0))
    c.squash(body, 1.38, 0.12, 0.42)
    c.tween(switch, 'position', 1.5, 0.12, (3, 0, 0))
    c.tween(switch, 'position', 3.55, 0.12, (-3, 0, 0))
    c.show(lamp, [(1.55, 3.6)], lamp.out)
    for t in (1.9, 2.5, 3.1):
        c.press(body.a, t, depth=0.6, axis=(0, 0, -1))
        c.hop(hero, t + 0.03, dur=0.45, height=4, squash=0.0)
    c.presses(body.b, (2.2, 2.8), depth=0.6, axis=(0, 0, -1))
    c.curve(body.dpad, 'rotation', 1.8, 1.5, lambda u: (0, 0, 12 * math.sin(2 * math.pi * 2 * u)))
    c.path(hero, 1.75, 1.6, [(3, 0, 0), (6, 0, 0), (3, 0, 0)])
    # a coin pops out over the hero's head at each press of A, wherever its run has taken it
    coin = parts.item(body, 'coin', 'coin', {'#': '#F0B020'}, -3.5, 34.5, 0)
    for t in (1.9, 2.5, 3.1):
        c.pop_out(coin, t + 0.1, 0.6, (c.value(hero, 'position', t + 0.25)[0], 7, 8))
    c.press(body.start, 1.7, depth=0.4, axis=(0, 0, -1))
    c.press(body.select, 3.4, depth=0.4, axis=(0, 0, -1))
    c.wiggle(body, 3.3, 0.6, amp=(0, 0, 6), cycles=2)
    return m


@card('gbc')
def game_boy_color(mid):
    m = Model(mid, 'Game Boy Color', UPRIGHT, note='the Game Boy Color in Dandelion yellow standing up, a cartridge in '
              'its back; its focused clip switches it on and it spins round for joy, a figure runs and hops on the '
              'colour screen, the infrared port blinks, then the cartridge flips out end over end and back in')
    body = game_boy_body(m, 'gbc')
    hero = body.hero
    c = m.clip('focused', 4.6)
    c.tween(body.switch, 'position', 0.12, 0.12, (2.5, 0, 0))
    c.show(body.lamp, [(0.2, 4.45)], body.lamp.out)
    c.hop(body, 0.3, dur=0.75, height=5, squash=0.15, spin=(0, 360, 0))
    c.path(hero, 1.15, 1.5, [(3, 0, 0), (6, 0, 0), (8, 0, 0), (4, 0, 0)])
    heart = parts.item(body, 'heart', 'heart', {'#': '#E8407A'}, -3.5, 32.5, 0)
    for t in (1.35, 1.95):
        c.press(body.a, t, depth=0.5, axis=(0, 0, -1))
        c.hop(hero, t + 0.03, dur=0.45, height=5, squash=0.0)
        # a heart pops out over the hero's head as it jumps (where its run has taken it: the path comes first)
        c.pop_out(heart, t + 0.1, 0.55, (c.value(hero, 'position', t + 0.25)[0], 8, 7.8))
    c.press(body.b, 2.3, depth=0.5, axis=(0, 0, -1))
    c.curve(body.dpad, 'rotation', 1.15, 1.4, rocking(12))
    c.show(body.ir, [(2.7, 2.8), (2.9, 3.0), (3.1, 3.2)], body.ir.out)
    flip_pop(c, body.cart, 3.2, 1.0, (0, 15, 0), (360, 0, 0))
    c.squash(body, 4.18, 0.1, 0.4)
    c.tween(body.switch, 'position', 4.4, 0.12, (-2.5, 0, 0))
    return m


# -- the Game Boy Advance -----------------------------------------------------------------------------------------
@card('gba')
def game_boy_advance(mid):
    m = Model(mid, 'Game Boy Advance', UPRIGHT, note='the indigo AGB-001 standing up, a cartridge in its top; its '
              'focused clip lights the power lamp, pops the cartridge out in a twirl and back, then steers left and '
              'right like a wheel while a figure runs on the screen, and clicks L and R')
    indigo, grey, bezel = '#5148B0', '#C4C4CC', '#2E2E36'
    body = m.part('body', (0, 0, 0))
    face = [R(9, 3, 20, 17, bezel), SCREEN(11, 5, 16, 11, 'sky'), H(13, 18, 12, '#9A9AB0'),
            P(31, 6, '#1E3A1E'), BTN(5, 15, grey, 2), BTN(5, 18, grey, 2)]
    face += [DIAG(29 + 2 * i, 24, 4, 'base-1.3') for i in range(4)]
    body.box((-19, 0, -4), (19, 27, 4), indigo, name='middle', front=face)
    for sx in (-1, 1):
        x0 = 19 * sx
        body.box((min(x0, x0 + 3 * sx), 2, -3.5), (max(x0, x0 + 3 * sx), 25, 3.5), indigo, name=f'wing{sx}')
        body.box((min(x0 + 3 * sx, x0 + 5 * sx), 5, -3), (max(x0 + 3 * sx, x0 + 5 * sx), 22, 3), indigo,
                 name=f'end{sx}')
    shoulder_l = parts.button(body, 'l', (-23, 25, -3.4), (-15, 26.6, 0.6), grey, pivot=(-19, 25, -1.4))
    shoulder_r = parts.button(body, 'r', (15, 25, -3.4), (23, 26.6, 0.6), grey, pivot=(19, 25, -1.4))
    dpad = parts.cross(body, 'dpad', -14.5, 17, 4, size=6, h=0.8, colour=grey, flat=False)
    b_btn = face_cap(body, 'b', 12.5, 12.5, 4, 3, grey, depth=0.9)
    a_btn = face_cap(body, 'a', 16.5, 14.5, 4, 3, grey, depth=0.9)
    lamp = parts.light(body, 'lamp', (12, 20, 4), (13, 21, 4), '#40FF60')
    cart = parts.cartridge(body, 'cart', (-6, 18, -3.8), (6, 30, -1.4), '#9A9AA2', label_face='back',
                           label={'art': ('#3050C0', '#FFD040', '#40A048')})
    hero = parts.pixels(body, 'hero', 'hero', {'#': '#E83A3A'}, -6, 18, 4)

    c = m.clip('focused', 4.6)
    c.show(lamp, [(0.15, 4.45)], lamp.out)
    c.squash(body, 0.15, 0.08, 0.3)
    flip_pop(c, cart, 0.3, 1.05, (0, 14, 0), (0, 360, 0))
    c.squash(body, 1.35, 0.1, 0.4)
    c.curve(body, 'rotation', 1.65, 1.7, lambda u: (0, 0, 13 * math.sin(math.pi * u) * math.sin(2 * math.pi * 2 * u)))
    c.path(hero, 1.65, 1.7, [(3, 0, 0), (6, 0, 0), (8, 0, 0), (4, 0, 0)])
    c.hop(hero, 2.05, dur=0.45, height=4, squash=0.0)
    c.hop(hero, 2.75, dur=0.45, height=4, squash=0.0)
    c.presses(a_btn, (2.02, 2.72), depth=0.5, axis=(0, 0, -1))
    # a star pops out over the hero's head at each press of A
    star = parts.item(body, 'star', 'star', {'#': '#F8E040'}, -3.5, 15.5, 0)
    for t in (2.02, 2.72):
        c.pop_out(star, t + 0.1, 0.6, (c.value(hero, 'position', t + 0.25)[0], 7, 7.3))
    c.press(b_btn, 2.4, depth=0.5, axis=(0, 0, -1))
    c.curve(dpad, 'rotation', 1.7, 1.5, rocking(12, 3))
    c.press(shoulder_l, 3.5, depth=0.7)
    c.press(shoulder_r, 3.75, depth=0.7)
    c.hop(body, 3.95, dur=0.5, height=2.5, squash=0.1)
    return m


# -- the Nintendo DS Lite and the Nintendo 3DS --------------------------------------------------------------------
# the hinge's axis is half the lid's thickness above the lower half's top (3.4), so the lid shuts flat onto it
HINGE_Y, HINGE_Z = 5.1, -11.5


def clamshell(m, kind):
    """The DS Lite (kind 'nds', in white) or the first 3DS (kind 'n3ds', in Aqua Blue), open on the table, its lid
    leaning back: returns the base's part, with .lid, .dpad, .a and (3DS) .pad and .slider."""
    if kind == 'nds':
        shell, inner, knob = '#F2F2F4', '#F2F2F4', '#D6D6DC'
    else:
        shell, inner, knob = '#2AA8CC', '#1C1E24', '#3A93B2'
    base = m.part('base', (0, 0, 0))
    if kind == 'nds':
        top = [R(12, 3, 18, 15, '#C8C8D0'),
               SCREEN(13, 4, 16, 13, 'title', title='TAP', bg=('#F4F4FA', '#DCE4F4'), fg='#3060C0'),
               C(37, 9, 0.8, '#B8B8C2'), C(35, 11, 0.8, '#B8B8C2'),
               C(39, 11, 0.8, '#B8B8C2'), C(37, 13, 0.8, '#B8B8C2'),
               P(35, 17, '#B8B8C2'), P(35, 19, '#B8B8C2')]
    else:
        top = [R(12, 2, 18, 15, '#1C1E24'),
               SCREEN(13, 3, 16, 12, 'title', title='3D', bg=('#E8F0F8', '#C8DCF0'), fg='#E83A3A'),
               C(6.5, 6, 2.8, 'base-0.8'), DPAD(4, 12, knob, 5),
               C(36, 10, 0.8, '#1E6A86'), C(34, 12, 0.8, '#1E6A86'),
               C(38, 12, 0.8, '#1E6A86'), C(36, 14, 0.8, '#1E6A86'),
               H(15, 18, 3, '#1E6A86'), H(20, 18, 2, '#E8E8F0'), H(25, 18, 3, '#1E6A86'), R(33, 19, 2, 2, '#1E6A86')]
    base.box((-21, 0, -11.5), (21, 3.4, 11.5), shell, name='lower', top=top,
             front=[H(17, 1, 8, 'base-1.2')], right=[R(2, 1, 4, 1, 'base-1.2')])
    base.box((-17, 3.4, -13), (17, 6, -10), shell, name='hinge')
    if kind == 'nds':
        base.dpad = parts.cross(base, 'dpad', -15, 3.4, 1.5, size=5, h=0.5, colour=knob)
    else:
        base.dpad = parts.cross(base, 'dpad', -14.5, 3.4, 4, size=5, h=0.4, colour=knob)
        base.pad = parts.stick(base, 'circle_pad', -14.5, 3.4, -5.5, colour='#9A9AA6', cap='#C8C8D4', w=3.6, h=1.2)
    base.a = top_cap(base, 'a', 18 if kind == 'nds' else 17, 3.4, -0.5 if kind == 'nds' else 0, 1.6, knob)
    lid = base.part('lid', (0, HINGE_Y, HINGE_Z), rot=(-20, 0, 0))
    if kind == 'nds':
        face = [R(12, 3, 18, 15, '#C8C8D0'), SCREEN(13, 4, 16, 13, 'sky'), DOTS(4, 8, 3, 3, '#B8B8C2'),
                DOTS(35, 8, 3, 3, '#B8B8C2')]
    else:
        face = [R(1, 1, 40, 21, inner), R(7, 3, 28, 16, '#0C0C10'), SCREEN(8, 4, 26, 14, 'sky'),
                C(21, 1.5, 0.8, '#3A4048'),
                DOTS(2, 9, 3, 3, '#3A3E48'), DOTS(37, 9, 3, 3, '#3A3E48'), V(39, 6, 8, '#3A3E48')]
    lid.box((-21, HINGE_Y, HINGE_Z - 1.7), (21, HINGE_Y + 23, HINGE_Z + 1.7), shell, name='lid_shell', front=face,
            back=[R(2, 2, 38, 19, 'base-0.3')] if kind == 'nds' else [R(16, 8, 10, 6, 'base-0.6')])
    base.lid = lid
    if kind == 'n3ds':
        base.slider = parts.button(lid, 'slider', (17.6, HINGE_Y + 9, HINGE_Z + 1.7),
                                   (18.6, HINGE_Y + 10.5, HINGE_Z + 2.2),
                                   '#B8BCC8', pivot=(18.1, HINGE_Y + 9, HINGE_Z + 1.7))
    return base


@card('nds')
def nintendo_ds(mid):
    m = Model(mid, 'Nintendo DS', TABLE,
              note='a white DS Lite open on the table; its focused clip draws the stylus out '
              'of its silo, flips it over the touch screen and taps three stars into place, while the D-pad and A '
              'play, then tucks the stylus away and nods the lid')
    base = clamshell(m, 'nds')
    stylus = base.part('stylus', (10, 1.7, -9.1))
    stylus.box((10, 1.3, -9.5), (20.9, 2.1, -8.7), '#B8BCC8', name='stylus_rod', rim=False, flat=ALL)
    stars = []
    for k, (x, z) in enumerate(((-4.5, -4.5), (0.5, -1), (-3, 2.5))):
        stars.append(flat_pixels(base, f'star{k}', ['.#.', '###', '.#.'], {'#': ('#F0B020', '#E84A8A', '#30A0E0')[k]},
                                 x - 1.5, z - 1.5, 3.42))
    c = m.clip('focused', 5.0)
    taps = ((-4.5, -4.5), (0.5, -1), (-3, 2.5))
    for k, star in enumerate(stars):
        c.hide(star, [(0.15, 1.51 + 0.45 * k)])
    # out of the silo, up and turned to stand on its tip, over the screen, three taps, and back the way it came
    c.tween(stylus, 'position', 0.2, 0.3, (13, 0, 0), ease='out')
    c.tween(stylus, 'position', 0.5, 0.3, (0, 6, 0))
    c.tween(stylus, 'rotation', 0.5, 0.3, (0, 0, 90))
    c.tween(stylus, 'position', 0.8, 0.4, (-25, 0, 8.1))
    for k, (x, z) in enumerate(taps):
        dx, dz = x + 2, z + 1
        c.path(stylus, 1.3 + 0.45 * k, 0.42, [(dx, 0, dz), (dx, -4, dz), (dx, 0, dz)])
    c.tween(stylus, 'position', 2.7, 0.4, (25, 0, -8.1))
    c.tween(stylus, 'position', 3.1, 0.3, (0, -6, 0))
    c.tween(stylus, 'rotation', 3.1, 0.3, (0, 0, -90))
    c.tween(stylus, 'position', 3.4, 0.35, (-13, 0, 0))
    c.curve(base.dpad, 'rotation', 1.3, 1.4,
            lambda u: (8 * math.sin(math.pi * u) * math.sin(2 * math.pi * 3 * u), 0, 0))
    c.presses(base.a, (1.5, 1.95, 2.4), depth=0.3)
    c.swing(base.lid, 3.9, 0.9, (22, 0, 0), hold=0.05, ease_out='inout', ease_back='out_back')
    c.squash(base, 4.3, 0.06, 0.35)
    return m


@card('n3ds')
def nintendo_3ds(mid):
    m = Model(mid, 'Nintendo 3DS', TABLE,
              note='the first 3DS in Aqua Blue, open on the table; its focused clip snaps the '
              'lid shut and springs it open, slides the 3D slider up so the figure on the top screen leaps out towards '
              'you while the Circle Pad steers, then slides it back')
    base = clamshell(m, 'n3ds')
    x0, ytop, z0 = -3, HINGE_Y + 13, HINGE_Z + 1.7
    hero = parts.pixels(base.lid, 'hero', 'hero', {'#': '#E83A3A'}, x0, ytop, z0 - 0.25, depth=0.3)
    c = m.clip('focused', 5.0)
    c.swing(base.lid, 0.15, 0.85, (110, 0, 0), hold=0.06, ease_out='in', ease_back='out_back')
    c.squash(base, 0.6, 0.08, 0.3)
    c.tween(base.slider, 'position', 1.3, 0.25, (0, 4, 0))
    c.tween(hero, 'position', 1.4, 0.5, (0, 0, 5), ease='out_back')
    c.path(hero, 2.0, 1.4, [(-4, 0, 0), (-7, 0, 0), (-2, 0, 0)])
    c.hop(hero, 2.2, dur=0.45, height=4, squash=0.0)
    c.hop(hero, 2.85, dur=0.45, height=4, squash=0.0)
    c.curve(base.pad, 'rotation', 2.0, 1.4, rocking(16))
    c.presses(base.a, (2.17, 2.82), depth=0.3)
    c.presses(base.dpad, (3.3,), depth=0.3)
    c.tween(hero, 'position', 3.55, 0.4, (0, 0, -5))
    c.tween(base.slider, 'position', 3.7, 0.25, (0, -4, 0))
    c.hop(base, 4.15, dur=0.5, height=2, squash=0.08)
    return m


# -- the Virtual Boy, the Game & Watch and the Pokemon mini -------------------------------------------------------
@card('virtualboy')
def virtual_boy(mid):
    m = Model(mid, 'Virtual Boy', UPRIGHT, note='the red Virtual Boy on its stand, its controller standing in front; '
              'its focused clip turns the unit round on its stand to show its eyes, where a made-up game plays in red '
              'on black, while the controller plays, then turns it back')
    red, black, ink = '#D21E26', '#1E1E22', '#8C1018'
    unit = m.part('unit', (0, 21, -1))
    unit.box((-20, 26, -12), (20, 33, 10), red, name='visor',
             front=[T(1, 1, 'VIRTUAL', ink), T(29, 1, 'BOY', ink)], top=[R(14, 4, 12, 6, '#8A8A92')])
    unit.box((-19, 21, -11), (19, 26, 9), black, name='visor_under',
             front=[R(0, 0, 6, 1, red), R(32, 0, 6, 1, red), R(13, 4, 12, 1, '#2E2E34')])
    eyes = [R(2, 1, 9, 6, '#08080A'), R(13, 1, 9, 6, '#08080A')]
    for x in (2, 13):
        eyes += [H(x, 5, 9, '#C01018'), H(x + 1, 3, 3, '#801014'), H(x + 5, 2, 3, '#801014')]
    unit.box((-12, 22, -15), (12, 30, -12), black, name='eyecup', back=eyes)
    figs = [parts.pixels(unit, f'eye{k}', ['.#.', '###', '#.#'], {'#': '#FF2A30'}, x, 27, -15.25, depth=0.25)
            for k, x in enumerate((-8.5, 2.5))]
    stand = m.part('stand', (0, 0, -1))
    stand.box((-1.5, 13, -2.5), (1.5, 21, 0.5), black, name='post')
    stand.box((-2.5, 12, -3), (2.5, 14, 1), black, name='joint')
    for sx in (-1, 1):
        stand.box((5 * sx - 0.9, -1.7, -1.9), (5 * sx + 0.9, 14.7, -0.1), black, name=f'leg{sx}', rot=(0, 0, 37.6 * sx),
                  origin=(5 * sx, 6.5, -1))
        stand.box((10 * sx - 1.5, 0, -2.5), (10 * sx + 1.5, 0.8, 0.5), black, name=f'foot{sx}')
    cx, cz = 12, 9
    pad = m.part('pad', (cx, 0, cz))
    pad.box((cx - 9, 4, cz - 1), (cx + 9, 12, cz + 1), black, name='pad_body',
            front=[DPAD(1, 1, '#3A3A40', 5), DPAD(13, 1, '#3A3A40', 5), P(6, 6, '#9A9AA2'), P(7, 5, '#9A9AA2'),
                   H(6, 2, 6, '#3A3A40')])
    pad.box((cx - 9, 0, cz - 1), (cx - 5, 4, cz + 1), black, name='grip_l')
    pad.box((cx + 5, 0, cz - 1), (cx + 9, 4, cz + 1), black, name='grip_r')
    a_btn = face_cap(pad, 'a', cx + 2.6, 6.3, cz + 1, 1.4, '#D82028', depth=0.5)
    b_btn = face_cap(pad, 'b', cx + 0.6, 5.6, cz + 1, 1.4, '#D82028', depth=0.5)

    c = m.clip('focused', 5.2)
    c.hop(pad, 0.1, dur=0.5, height=2.5, squash=0.12)
    c.tween(unit, 'rotation', 0.55, 0.85, (0, 180, 0), ease='out_back')
    for k, fig in enumerate(figs):
        c.path(fig, 1.5, 1.6, [(2, 0, 0), (4, 0, 0), (2, 0, 0)])
        c.hop(fig, 1.75 + 0.04 * k, dur=0.4, height=2.5, squash=0.0)
        c.hop(fig, 2.45 + 0.04 * k, dur=0.4, height=2.5, squash=0.0)
    c.presses(a_btn, (1.72, 2.42), depth=0.4, axis=(0, 0, -1))
    c.press(b_btn, 2.1, depth=0.4, axis=(0, 0, -1))
    c.wiggle(pad, 1.6, 1.5, amp=(0, 0, 4), cycles=3)
    c.tween(unit, 'rotation', 3.3, 0.85, (0, -180, 0), ease='out_back')
    c.squash(stand, 4.2, 0.06, 0.4)
    c.wiggle(unit, 4.25, 0.7, amp=(4, 0, 0), cycles=2)
    return m


@card('gameandwatch')
def game_and_watch(mid):
    m = Model(mid, 'Game & Watch', TABLE, note='a Multi Screen Game & Watch in brown and cream, open on the table, a '
              'made-up game on its two LCD screens; its focused clip presses GAME A and steps the figures across both '
              'screens as an LCD does while the cross rocks and JUMP fires, then snaps it shut and springs it open')
    brown, cream, frame, lcd = '#5E3520', '#E6D6AE', '#2A1A12', '#C4C8B0'
    base = m.part('base', (0, 0, 0))
    screen = [R(11, 3, 18, 14, frame), R(12, 4, 16, 12, lcd)]
    # the lower screen's made-up game: girders, a ladder and a flag to reach
    screen += [H(12, 14, 16, LCD_INK), H(19, 10, 9, LCD_INK), V(23, 11, 3, LCD_INK), V(25, 11, 3, LCD_INK),
               P(24, 12, LCD_INK), H(12, 6, 10, LCD_INK), V(14, 4, 2, LCD_INK), P(15, 4, LCD_INK)]
    base.box((-20, 0, -13), (20, 3.5, 13), brown, name='lower',
             top=screen + [R(2, 13, 8, 9, cream), R(31, 13, 7, 8, cream), R(2, 3, 7, 5, cream), H(3, 5, 5, brown),
                           R(14, 19, 12, 3, frame), R(32, 3, 3, 1, LCD_INK), R(32, 7, 3, 1, LCD_INK)])
    base.box((-18, 2, -15), (18, 6.5, -11.5), brown, name='hinge')
    cross = parts.cross(base, 'cross', -14, 3.5, 4.5, size=5, h=0.5, colour='#1A1A1E')
    jump = top_cap(base, 'jump', 14.5, 3.5, 3.5, 3, '#1A1A1E', depth=0.6)
    game_a = parts.button(base, 'game_a', (12, 3.5, -8), (15, 3.9, -7), '#1A1A1E')
    fig = flat_pixels(base, 'figure', ['.#.', '###', '#.#'], {'#': LCD_INK}, -7, -2, 3.52)
    lid = base.part('lid', (0, 5.25, -13), rot=(-18, 0, 0))
    upper = [R(1, 1, 38, 2, cream), R(10, 5, 20, 15, frame), R(11, 6, 18, 13, lcd)]
    # the upper screen: a made-up crane on its tower, and the sun
    upper += [V(14, 9, 9, LCD_INK), V(16, 9, 9, LCD_INK), H(14, 9, 12, LCD_INK), V(25, 10, 3, LCD_INK),
              C(26, 8, 1.2, LCD_INK), H(11, 18, 18, LCD_INK)]
    lid.box((-20, 5.25, -14.75), (20, 31.25, -11.25), brown, name='upper', front=upper,
            back=[R(2, 2, 36, 22, '#B8B4AC'), R(4, 9, 14, 6, cream)])
    bird = parts.pixels(lid, 'bird', ['#.#', '.#.'], {'#': LCD_INK}, -5, 24.25, -11.25, depth=0.2)

    c = m.clip('focused', 5.0)
    c.press(game_a, 0.15, depth=0.3)
    # an LCD's figures don't glide: they jump from one drawn place to the next
    steps = [(0.4, (2, 0, 0)), (0.65, (4, 0, 0)), (0.9, (6, 0, 0)), (1.15, (8, 0, 0)), (1.4, (10, 0, 0)),
             (1.65, (10, 0, -2)), (1.9, (10, 0, -4)), (2.15, (12, 0, -4)), (2.4, (12, 0, -5.5)), (2.6, (12, 0, -4)),
             (2.85, (0, 0, 0))]
    for t, v in steps:
        c.step(fig, 'position', t, v)
    for k, t in enumerate((0.55, 0.95, 1.35, 1.75, 2.15, 2.55)):
        c.step(bird, 'position', t, (2 * (k % 2 + 1), 0, 0) if k < 5 else (0, 0, 0))
    c.curve(cross, 'rotation', 0.4, 1.0, lambda u: (0, 0, 9 * math.sin(math.pi * u) * math.sin(2 * math.pi * 3 * u)))
    c.presses(jump, (2.38,), depth=0.4)
    c.presses(cross, (0.62, 1.12, 1.62), depth=0.3)
    c.swing(lid, 3.0, 1.2, (104, 0, 0), hold=0.12, ease_out='in', ease_back='out_back')
    c.squash(base, 3.55, 0.08, 0.35)
    c.hop(base, 4.35, dur=0.5, height=2, squash=0.08)
    return m


def mini_lcd(x, y, w, h, t=0.0, length=0.0):
    """The Pokemon mini's made-up game on its two-tone LCD: a ledge and a ball over the ground; while it plays, the
    ledge goes by and the ball bounces."""
    lift = round(2 * abs(math.sin(math.pi * max(1, round(length / 0.8)) * t / length))) if length else 0
    s = video.loop_shift(t, length, w, 3.0)
    ledge = [P(x + (7 + k - s) % w, y + 5, LCD_INK) for k in range(5)]
    return [R(x, y, w, h, '#B8C4A8'), H(x, y + 7, w, LCD_INK)] + ledge + [C(x + 12.5, y + 2.5 - lift, 1.2, LCD_INK)]


mini_lcd.moves = True


@card('pokemini')
def pokemon_mini(mid):
    m = Model(mid, 'Pokemon mini', UPRIGHT, note='the Pokemon mini in Wooper Blue standing up, a made-up game on its '
              'LCD; its focused clip plays it on the D-pad and A, then shakes the handheld for its shock sensor so the '
              'figure tumbles, and pops the little cartridge out of its top in a twirl and back')
    front, back, knob, bezel, lcd = '#7EC4EC', '#3A82C4', '#2A62AE', '#1C2026', '#B8C4A8'
    body = m.part('body', (0, 0, 0))
    face = [R(9, 2, 22, 16, bezel), P(9, 2, 'base'), P(30, 2, 'base'), P(9, 17, 'base'), P(30, 17, 'base'),
            PICTURE(12, 4, 16, 9, mini_lcd), T('c', 13, 'MINI', '#F2D020'), BTN(19, 20, '#A8ACB4', 2),
            P(19, 23, '#2A4A70')]
    body.box((-20, 4, 0), (20, 30, 4), front, name='face', front=face)
    body.box((-18, 30, 0.2), (18, 31, 3.8), front, name='brow')
    body.box((-17, 1.5, 0), (17, 4, 4), front, name='chin')
    body.box((-20, 4, -8), (20, 30, 0), back, name='back', back=[R(12, 8, 16, 10, 'base-0.5')])
    body.box((-17, 1, -8), (17, 4, 0), back, name='back_chin')
    body.box((-13, 0, -7.5), (13, 1.5, 3.5), back, name='foot')
    dpad = parts.cross(body, 'dpad', -14, 10, 4, size=6, h=1, colour=knob, flat=False)
    a_btn = face_cap(body, 'a', 13.5, 13, 4, 3.4, knob, depth=1.1)
    b_btn = face_cap(body, 'b', 8, 10, 4, 3.4, knob, depth=1.1)
    cart = parts.cartridge(body, 'cart', (-5, 26, -6.5), (5, 34, -3.5), '#E8E8EC', label_face='front',
                           label={'bg': '#F8F4E4', 'art': ('#3A90D8', '#FFD040', '#3AA048')}, grip=False)
    fig = parts.pixels(body, 'figure', ['#...#', '.###.', '#.#.#', '#####', '.#.#.'], {'#': LCD_INK}, -7, 24, 4,
                       pivot=(-4.5, 21.5, 4))

    c = m.clip('focused', 4.8)
    c.squash(body, 0.1, 0.08, 0.3)
    c.path(fig, 0.4, 1.4, [(3, 0, 0), (6, 0, 0), (8, 0, 0), (4, 0, 0)])
    c.hop(fig, 0.6, dur=0.4, height=3, squash=0.0)
    c.hop(fig, 1.2, dur=0.4, height=3, squash=0.0)
    c.presses(a_btn, (0.57, 1.17), depth=0.6, axis=(0, 0, -1))
    c.press(b_btn, 0.9, depth=0.6, axis=(0, 0, -1))
    c.curve(dpad, 'rotation', 0.4, 1.4, rocking(12))
    c.shake(body, 1.95, 0.75, amp=(1.2, 0.3, 0), cycles=8)
    c.wiggle(body, 1.95, 0.75, amp=(0, 0, 7), cycles=4)
    c.turn(fig, 2.0, 0.7, (0, 0, -360))
    flip_pop(c, cart, 2.95, 1.05, (0, 13, 0), (0, 360, 0))
    c.squash(body, 4.0, 0.1, 0.4)
    return m
