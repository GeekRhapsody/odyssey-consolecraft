"""Sega's consoles and handhelds: the SG-1000, the Master System, the Mega Drive and the add-ons that stand under it
or plug into it, the Saturn, the Dreamcast, the Game Gear and the Pico."""
import math

from craft import DESK, TABLE, UPRIGHT, C, DOTS, H, P, R, S, SCREEN, SLOT, T, V, VENTS, Model, font, parts
from craft.motion import out_back
from systems import card

# Narrow glyphs for badges a few pixels too small for T()'s 3x5 letters.
NARROW = {'1': ['.#', '##', '.#', '.#', '.#'], 'I': ['#'] * 5, '-': ['..', '..', '##', '..', '..']}


def word(text):
    """text as sprite rows ('#' lit) in the 3x5 font with a narrow 1, I and hyphen, for S()."""
    rows = [''] * 5
    for k, ch in enumerate(text):
        g = NARROW.get(ch) or font.glyph(ch)
        for j in range(5):
            rows[j] += ('.' if k else '') + g[j]
    return rows


def ART(x, y, w, h, sky='#26306E', moon='#F8E8A8', land='#121430', title='#F8C030', band='#101014',
        ink='#E8E8EE', mark='#D82A2A'):
    """A made-up game's label filling its rectangle, as box art is: a band along its top with the publisher's and
    the system's marks, the title in big letters under it, and a moonlit picture below (a paint operation, like
    craft's own)."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        cv.rect(X, Y, w, h, sky)
        cv.disc(X + w * 0.72, Y + 3 + (h - 3) * 0.45, max(0.8, min(w, h - 3) * 0.22), moon)
        for i in range(w):
            hill = int(max(0, (h - 3) * 0.6 - abs(i - w * 0.28) * 0.6))
            if hill:
                cv.rect(X + i, Y + h - hill, 1, hill, land)
        cv.rect(X, Y, w, 1, band)
        cv.rect(X + 1, Y, 2, 1, ink)
        cv.rect(X + w - 4, Y, 3, 1, mark)
        cv.rect(X + 1, Y + 1, w - 2, 2, title)
        cv.rect(X + 2, Y + 3, w - 4, 1, (title, -2.5))
    return paint


def plate(parent, name, cx, y, cz, w, d, colour, h=1.0, top=None, groove=None, bottom=None, lift=0.025):
    """A round or oval plate lying on y the blocky way: two arms in a cross and a box between them, each a little
    higher than the one before so their tops never share a plane. top= paints the middle box (0.72 of w and d);
    groove= rings a round plate 2 pixels in from its edge in that colour; bottom= colours the underside (a lid's
    inside). Returns its top's height."""
    sizes = ((w, round(d * 0.4)), (round(w * 0.4), d), (round(w * 0.72), round(d * 0.72)))
    for i, (bw, bd) in enumerate(sizes):
        ops = [C(bw / 2, bd / 2, w / 2 - 2, groove), C(bw / 2, bd / 2, w / 2 - 3, 'base+0.3')] if groove else []
        if i == 2:
            ops += list(top or [])
        under = {'bottom': [R(0, 0, bw, bd, bottom)]} if bottom else {}
        parent.box((cx - bw / 2, y + lift * i, cz - bd / 2), (cx + bw / 2, y + h + lift * i, cz + bd / 2), colour,
                   rim=False, name=f'{name}_{i}', top=ops, **under)
    return y + h + lift * 2


def rounded(parent, name, frm, to, colour, cut=2, top=None, bottom=None, lift=0.02, **faces):
    """A box with its four upright edges cut off: two boxes in a cross, the one running front to back a little
    higher, its top painted with top= (the box's width less 2 cut, its whole depth)."""
    (x0, y0, z0), (x1, y1, z1) = frm, to
    under = {'bottom': [R(0, 0, round(x1 - x0), round(z1 - z0), bottom)]} if bottom else {}
    parent.box((x0, y0, z0 + cut), (x1, y1, z1 - cut), colour, name=f'{name}_wide', **under, **faces)
    parent.box((x0 + cut, y0 + lift, z0), (x1 - cut, y1 + lift, z1), colour, name=f'{name}_deep', top=list(top or []),
               **under, **faces)


def silver_disc(parent, name, cx, y, cz, r=6.5, label=('#E04848', '#F0D040'), colour='#C8CED8', under='#A8B0C2'):
    """parts.disc, silver underneath too, so it still reads as a disc when a clip flips it over."""
    part = parts.disc(parent, name, cx, y, cz, r=r, colour=colour, label=label)
    for b in part.children:
        b.flat.discard('bottom')
        b.faces['bottom'] = [R(0, 0, round(b.to[0] - b.frm[0]), round(b.to[2] - b.frm[2]), under),
                             C((b.to[0] - b.frm[0]) / 2, (b.to[2] - b.frm[2]) / 2, 1.2, '#202028')]
    return part


# -- the Mega Drive, which the Mega-CD's, the Sega CD's and the 32X's cards stand it on or plug into -----------------
MD_BLACK, MD_DECK, GOLD = '#1F1F25', '#25252C', '#D9B24A'
# Each region's printing: the 16-BIT tab's band, RESET, the pad's START and the colour of the name on the front.
MD_LOOK = {
    'eu': {'band': '#E6E4DC', 'reset': '#C4C8CE', 'start': '#B4B6BC', 'ink': '#C8C8CE'},
    'us': {'band': '#C8303A', 'reset': '#C4C8CE', 'start': '#3A3A42', 'ink': '#C8C8CE'},
    'jp': {'band': '#C02A78', 'reset': '#3A6AD0', 'start': '#3A6AD0', 'ink': '#D04848'},
}
DISC_X, DISC_Z = 7, -2          # the middle of the Mega Drive's disc
SLOT_Z = (-8.7, -6.3)           # a cartridge's back and front in the slot


def md_cart(parent, name, y0, art=None, width=18, colour=MD_BLACK):
    """A Mega Drive cartridge standing in the slot of a Mega Drive standing on y0, its label (art= ART's colours)
    facing the front, its pivot at its foot (so it pops straight up out of the slot)."""
    x0, x1 = DISC_X - width / 2, DISC_X + width / 2
    cart = parent.part(name, (DISC_X, y0 + 4, (SLOT_Z[0] + SLOT_Z[1]) / 2))
    cart.box((x0, y0 + 4, SLOT_Z[0]), (x1, y0 + 19, SLOT_Z[1]), colour, name=f'{name}_shell',
             front=[ART(1, 1, width - 2, 8, **(art or {}))], back=[R(2, 1, width - 4, 6, 'base+0.5')],
             top=[H(1, 1, width - 2, 'base-1')])
    return cart


def mega_drive(parent, y0=0.0, region='eu', cart=True):
    """The first Mega Drive, 48 x 32 and 9 high to its disc, standing on y0, its front towards +z and its middle on
    x = 0, z = 0: the body, the vents, the control panel, the disc and its 16-BIT tab, a cartridge in the slot.
    Returns its part, with .cart (or None), .power (the slider), .reset and .lamp (the power light)."""
    look = MD_LOOK[region]
    y = y0
    md = parent.part('megadrive', (0, y0, 0))
    md.box((-24, y, -16), (24, y + 5, 16), MD_BLACK, name='md_lower',
           front=[P(4, 2, '#060608'), R(31, 1, 5, 2, '#0A0A0C'), R(38, 1, 5, 2, '#0A0A0C'), H(31, 3, 5, 'base+0.8'),
                  H(38, 3, 5, 'base+0.8')],
           right=[R(6, 1, 18, 3, 'base-0.6'), H(6, 1, 18, 'base-1.4')],
           back=[R(6, 1, 4, 2, '#0A0A0C'), R(14, 1, 3, 2, '#0A0A0C'), P(22, 2, '#0A0A0C'), P(25, 2, '#0A0A0C')])
    # the deck: the control panel in its front left; the name along its front is too small for letters, so a line
    panel = [R(3, 19, 14, 8, 'base-0.7'), V(5, 20, 6, '#08080A'), R(4, 22, 3, 2, '#3C3C44'),
             R(9, 20, 6, 2, '#08080A'), H(9, 25, 6, 'base-0.2'), T(4, 27, 'VOL', 'base+1.2', tiny=True)]
    md.box((-24, y + 5, -16), (24, y + 8, 13), MD_DECK, name='md_upper', top=panel,
           front=[H(26, 1, 11, look['ink']), H(39, 1, 5, look['ink'])])
    md.box((-22, y + 8, -15), (-9, y + 9.5, -5), MD_DECK, name='md_vents',
           top=[VENTS(1, 1, 11, 8, 'base-1.6', period=2, vertical=True)])
    # the disc, the slot across its back and the 16-BIT tab at its front, the power light in the tab's band
    tab = [R(1, 3, 18, 3, '#050507'), S('c', 10, word('16-BIT'), {'#': GOLD}),
           R(5, 15, 10, 2, look['band']), R(9, 15, 2, 2, '#5A1010')]
    if region == 'us':
        tab.append(T('c', 6, 'GENESIS', '#F0F0F0', tiny=True))
    top = plate(md, 'md_disc', DISC_X, y + 8, DISC_Z, 28, 28, MD_DECK, top=tab, groove='base-1.2')
    md.lamp = parts.light(md, 'md_power_lamp', (DISC_X - 1, 0, 3), (DISC_X + 1, top, 5), '#FF2A1A', face='top')
    md.power = parts.button(md, 'md_power', (-12, y + 8.02, 4.2), (-10.4, y + 8.8, 5.8), '#3C3C44')
    md.reset = parts.button(md, 'md_reset', (-16, y + 8.02, 7), (-11, y + 8.7, 9), look['reset'],
                            top=[H(1, 0, 3, 'base+1')])
    md.cart = md_cart(md, 'md_cart', y0) if cart else None
    return md


def md_pad(parent, cx, cz, region='eu'):
    """The Mega Drive's three-button pad lying on the table: its D-pad, A, B and C, START. Returns its part, with
    .dpad, .a, .b, .c and .start."""
    black = '#1E1E23'
    pad = parent.part('pad', (cx, 0, cz))
    pad.box((cx - 11, 0, cz - 4), (cx + 11, 2.6, cz + 3), black, name='pad_body',
            top=[C(5, 3.5, 3.4, 'base-0.8'), C(16.5, 3.5, 4.2, 'base-0.5')])
    pad.box((cx - 8, 0, cz - 5.5), (cx + 8, 2.3, cz - 4), black, name='pad_back')
    pad.box((cx - 11, 0, cz + 3), (cx - 3.5, 2.4, cz + 6.5), black, name='pad_grip_l')
    pad.box((cx + 3.5, 0, cz + 3), (cx + 11, 2.4, cz + 6.5), black, name='pad_grip_r')
    pad.box((cx - 9.5, 0, cz + 6.5), (cx - 5, 2.1, cz + 8), black, name='pad_grip_l2')
    pad.box((cx + 5, 0, cz + 6.5), (cx + 9.5, 2.1, cz + 8), black, name='pad_grip_r2')
    pad.dpad = parts.cross(pad, 'pad_dpad', cx - 6, 2.62, cz - 0.5, size=5, h=0.6, colour='#34343C')
    pad.a, pad.b, pad.c = (parts.button(pad, f'pad_{k}', (cx + x - 1, 2.62, cz + z - 1), (cx + x + 1, 3.3, cz + z + 1),
                                        '#36363E', top=[P(0, 0, 'base+1.5')])
                           for k, (x, z) in (('a', (3.5, 1.3)), ('b', (6, 0.2)), ('c', (8.5, -0.9))))
    pad.start = parts.button(pad, 'pad_start', (cx + 3, 2.62, cz - 3.4), (cx + 5.4, 3.0, cz - 2.4), MD_LOOK[region]['start'])
    return pad


CD_H = 10      # the Mega-CD's height: the Mega Drive stands on it


def mega_cd(parent, region='eu'):
    """The first Mega-CD, its motorised tray in the left of its front and the housing that joins it to the Mega
    Drive's expansion port standing up its right side; returns its part, with .tray (the tray and the disc on it,
    inside at rest), .disc, .ready and .access (its lights)."""
    name = 'SEGA CD' if region == 'us' else 'MEGA-CD'
    cd = parent.part('megacd', (0, 0, 0))
    cd.box((-20, 0, -13), (20, 1, 13), '#141418', name='cd_plinth')
    # the front: the panel at its right with READY and ACCESS and their lights
    front = [R(26, 1, 17, 6, '#34343C'), R(27, 2, 6, 2, '#5A5A64'), R(36, 2, 6, 2, '#5A5A64'),
             T(34, 2, 'CD', '#D8D8DC', tiny=True), R(28, 5, 2, 1, '#1E4A26'), R(38, 5, 2, 1, '#4A2A1E')]
    cd.box((-23, 1, -15), (23, CD_H, 15), MD_BLACK, name='cd_body', front=front,
           left=[VENTS(4, 2, 22, 5, 'base-1.2', period=2, vertical=True)])
    cd.box((23, 1.5, -10), (26.5, CD_H + 5.5, 6), MD_BLACK, name='cd_side',
           right=[R(2, 2, 12, 10, 'base-0.5'), H(2, 2, 12, 'base-1.2')])
    tray = cd.part('cd_tray', (-10, 4, 15))
    tray.box((-21, 3.5, 14.7), (1, 7.5, 15.3), MD_BLACK, name='cd_door',
             front=[R(1, 1, 20, 2, '#101014'), T('c', 1, name, '#E8E8EE', tiny=True)])
    tray.box((-20, 4, -6), (0, 4.8, 14.7), '#2A2A30', name='cd_bed', top=[C(10, 10.2, 7.5, '#16161A')])
    cd.tray = tray
    cd.disc = silver_disc(tray, 'cd_disc', -10, 4.82, 4.2, label=('#D83A3A', '#F4D040'))
    cd.ready = parts.light(cd, 'cd_ready', (5, 3, 0), (7, 4, 15), '#4CFF5A')
    cd.access = parts.light(cd, 'cd_access', (15, 3, 0), (17, 4, 15), '#FF8A2A')
    return cd


def anticipate(c, part, t, dur=0.3, k=0.08):
    """A crouch before a move: squashed down and spread a little, and back."""
    c.curve(part, 'scale', t, dur, lambda u: (k * 0.5 * math.sin(math.pi * u), -k * math.sin(math.pi * u),
                                              k * 0.5 * math.sin(math.pi * u)))


@card('megadrive')
def megadrive(mid):
    m = Model(mid, 'Mega Drive', TABLE, note='the first Mega Drive, the European one in black, a cartridge standing in '
              'its slot and its three-button pad in front; its focused clip pops the cartridge out in a spin and back '
              'in, slides POWER on and lights the 16-BIT tab, then plays C, B and A on the pad and ends in a hop')
    md = mega_drive(m, 0, 'eu')
    pad = md_pad(m, -13, 25, 'eu')

    c = m.clip('focused', 4.8)
    anticipate(c, md, 0.0, 0.32, 0.06)
    c.pop(md.cart, 0.28, 1.1, (0, 18, 0), spin=(0, 360, 0))
    c.squash(md, 1.36, 0.1, 0.4)
    c.tween(md.power, 'position', 1.6, 0.14, (-1.6, 0, 0))
    c.show(md.lamp, [(1.7, 4.35)], md.lamp.out)
    c.press(pad.start, 1.85, depth=0.3)
    c.path(pad.dpad, 2.05, 1.2, [(0, 0, -12), (12, 0, 0), (0, 0, 12), (-12, 0, 0)], channel='rotation')
    for b, t in ((pad.c, 2.15), (pad.b, 2.35), (pad.a, 2.55), (pad.c, 2.85), (pad.a, 3.05), (pad.b, 3.2)):
        c.press(b, t, depth=0.5, dur=0.16)
    c.wiggle(pad, 2.1, 1.3, amp=(0, 7, 0), cycles=2)
    c.hop(pad, 3.55, dur=0.6, height=4, squash=0.2)
    c.wiggle(pad, 3.6, 0.9, amp=(0, 22, 0), cycles=1.5)
    c.tween(md.power, 'position', 4.25, 0.14, (1.6, 0, 0))
    return m


@card('megacd', 'segacd', 'megacdjp')
def megacd(mid):
    region = {'megacd': 'eu', 'segacd': 'us', 'megacdjp': 'jp'}[mid]
    title, what = {'eu': ('Mega-CD', 'the European Mega Drive on the first Mega-CD'),
                   'us': ('Sega CD', 'the Genesis on the first Sega CD, as North America printed them'),
                   'jp': ('Mega-CD (JP)', 'the Japanese Mega Drive on the first Mega-CD')}[region]
    m = Model(mid, title, TABLE, note=f'{what}, a cartridge in the Mega Drive; its focused clip slides the tray out, '
              'flips a disc up off it and back, takes it in while READY lights and ACCESS flickers, and the Mega Drive '
              'jumps at the spin-up')
    stack = m.part('stack', (0, 0, 0))
    cd = mega_cd(stack, region)
    md = mega_drive(stack, CD_H + 0.02, region)

    c = m.clip('focused', 5.2)
    c.show(cd.access, [(0.1, 0.3), (0.45, 0.65)], cd.access.out)
    c.slide(cd.tray, 0.3, 3.0, (0, 0, 15), hold=1.6)
    c.pop(cd.disc, 1.05, 1.2, (0, 11, 8), spin=(360, 0, 0))
    c.squash(cd.disc, 2.25, 0.25, 0.35)
    c.show(cd.ready, [(3.3, 5.0)], cd.ready.out)
    c.show(cd.access, [(3.4, 3.6), (3.75, 3.9), (4.05, 4.35), (4.5, 4.65)], cd.access.out)
    c.show(md.lamp, [(3.35, 5.0)], md.lamp.out)
    c.hop(md, 3.5, dur=0.6, height=3.5, squash=0.14)
    c.wiggle(stack, 4.2, 0.8, amp=(0, 0, 3), cycles=2)
    return m


def x32(parent, y):
    """The 32X plugged into the slot of a Mega Drive standing on y: its stem in the slot, its wide cap over the disc,
    32X on its top and its own slot behind that, a cartridge standing in it. Returns its part (pivot at the stem's
    foot), with .cart."""
    p = parent.part('x32', (DISC_X, y + 4, -7.5))
    p.box((DISC_X - 8, y + 4, -8.8), (DISC_X + 8, y + 10.5, -6.2), MD_BLACK, name='x32_stem')
    p.box((DISC_X - 10, y + 10.5, -13), (DISC_X + 10, y + 12.5, 2), MD_BLACK, name='x32_under')
    p.box((DISC_X - 13, y + 12.5, -15), (DISC_X + 13, y + 17, 4), '#26262E', name='x32_cap',
          top=[R(3, 10, 20, 8, '#16161C'), S(8, 11, word('32'), {'#': '#E8E8F0'}), S(15, 11, word('X'), {'#': '#E03A30'}),
               H(5, 17, 16, 'base-1')],
          front=[H(2, 1, 22, 'base+0.8')], right=[VENTS(3, 1, 6, 3, 'base-1.2', period=2, vertical=True)],
          left=[VENTS(10, 1, 6, 3, 'base-1.2', period=2, vertical=True)])
    p.box((DISC_X - 10, y + 17, -12), (DISC_X + 10, y + 18, -4), '#2C2C34', name='x32_ridge',
          top=[R(1, 2, 18, 4, '#050507')])
    p.cart = p.part('x32_cart', (DISC_X, y + 15, -8))
    p.cart.box((DISC_X - 8, y + 15, -9.2), (DISC_X + 8, y + 27, -6.8), MD_BLACK, name='x32_cart_shell',
               front=[ART(1, 1, 14, 7, sky='#D04A2A', moon='#F8E060', land='#3A1A4A', title='#F0F0F0')],
               back=[R(2, 1, 12, 5, 'base+0.5')], top=[H(1, 1, 14, 'base-1')])
    return p


@card('sega32x')
def sega32x(mid):
    m = Model(mid, '32X', TABLE, note='a 32X plugged into the European Mega Drive, a cartridge standing in it; its '
              'focused clip leaps the 32X out of the slot in a turn and plugs it back in with a thump, switches on, '
              'then flips the cartridge out end over end and back')
    md = mega_drive(m, 0, 'eu', cart=False)
    unit = x32(md, 0)

    c = m.clip('focused', 4.8)
    anticipate(c, md, 0.0, 0.3, 0.07)
    # the turn waits until the stem is out of the slot, and ends before it goes back in
    c.hop(unit, 0.2, dur=1.25, height=11, squash=0.16)
    c.turn(unit, 0.56, 0.36, (0, 360, 0))
    c.squash(md, 1.42, 0.12, 0.45)
    c.tween(md.power, 'position', 1.85, 0.14, (-1.6, 0, 0))
    c.show(md.lamp, [(1.95, 4.4)], md.lamp.out)
    c.pop(unit.cart, 2.2, 1.15, (0, 14, 0), spin=(360, 0, 0))
    c.squash(unit, 3.35, 0.14, 0.4)
    c.wiggle(unit, 3.75, 0.7, amp=(0, 0, 7), cycles=2)
    c.tween(md.power, 'position', 4.3, 0.14, (1.6, 0, 0))
    return m


# -- the Saturn: the black Model 1 and the white Saturn of Japan, the HST-3220 -----------------------------------------
SATURN_LOOK = {
    'saturn': {'title': 'Saturn', 'body': '#2A2A31', 'band': '#111115', 'lid': '#2E2E36', 'flap': '#1C1C22',
               'power': '#3E3E48', 'open': '#3E3E48', 'reset': '#3E3E48', 'lamp': '#FF9A2A', 'lamp_x': 8,
               'pad': '#232329', 'dpad': '#3A3A44', 'abc': ('#3C3C46',) * 3, 'xyz': '#3C3C46', 'start': '#3C3C46',
               'lr': '#33333C', 'ink': '#B8B8C6', 'vents': True},
    'saturnjp': {'title': 'Saturn (JP)', 'body': '#E4E3DD', 'band': '#9EA0A8', 'lid': '#EAE9E3', 'flap': '#8E9098',
                 'power': '#8C8E98', 'open': '#C8307E', 'reset': '#8C8E98', 'lamp': '#4CFF5A', 'lamp_x': -10,
                 'pad': '#ECEBE5', 'dpad': '#4A4A54', 'abc': ('#3AAA4A', '#F0C030', '#3A6AD0'), 'xyz': '#A2A4AC',
                 'start': '#C8307E', 'lr': '#C8307E', 'ink': '#3A4A8A', 'vents': False},
}


def saturn_pad(parent, cx, cz, look):
    """A Saturn control pad lying on the table: its D-pad, A B C (parts) and X Y Z, START, L and R. Returns its part,
    with .dpad, .a, .b, .c and .start."""
    col = look['pad']
    pad = parent.part('pad', (cx, 0, cz))
    pad.box((cx - 11, 0, cz - 4), (cx + 11, 2.8, cz + 3.5), col, name='pad_body',
            top=[C(5, 3.5, 3.6, 'base-0.6'), H(9, 1, 4, look['ink'])])
    pad.box((cx - 7, 0, cz - 5), (cx + 7, 2.6, cz - 4), col, name='pad_back')
    for side in (-1, 1):
        x0, x1 = sorted((cx + side * 4, cx + side * 11))
        pad.box((x0, 0, cz + 3.5), (x1, 2.6, cz + 7), col, name='pad_grip')
        x0, x1 = sorted((cx + side * 5.5, cx + side * 10))
        pad.box((x0, 0, cz + 7), (x1, 2.3, cz + 8.5), col, name='pad_tip')
        x0, x1 = sorted((cx + side * 6.5, cx + side * 10.5))
        pad.box((x0, 2.82, cz - 4), (x1, 3.3, cz - 2.9), look['lr'], rim=False, name='pad_shoulder')
    pad.dpad = parts.cross(pad, 'pad_dpad', cx - 6, 2.82, cz - 0.2, size=5, h=0.55, colour=look['dpad'])
    for x, z in ((3.6, -0.9), (6, -1.4), (8.4, -1.9)):
        pad.box((cx + x - 0.8, 2.82, cz + z - 0.8), (cx + x + 0.8, 3.25, cz + z + 0.8), look['xyz'], rim=False,
                name='pad_xyz', top=[P(0, 0, 'base+1.2')])
    pad.a, pad.b, pad.c = (parts.button(pad, f'pad_{k}', (cx + x - 1, 2.82, cz + z - 1), (cx + x + 1, 3.45, cz + z + 1),
                                        col_, top=[P(0, 0, 'base+1.4')])
                           for k, (x, z), col_ in zip('abc', ((3.4, 1.2), (6, 0.6), (8.6, 0)), look['abc']))
    pad.start = parts.button(pad, 'pad_start', (cx - 0.8, 2.82, cz + 1.2), (cx + 0.8, 3.2, cz + 2.2), look['start'])
    return pad


@card('saturn', 'saturnjp')
def saturn(mid):
    look = SATURN_LOOK[mid]
    what = ('the black Model 1 and its control pad' if mid == 'saturn' else
            'the white Saturn of Japan, the HST-3220, and its white pad with coloured buttons')
    m = Model(mid, look['title'], TABLE, note=f'{what}; its focused clip presses OPEN and springs the lid up, tosses '
              'a disc out of the well in a flip and catches it, snaps the lid shut, presses POWER as the light comes '
              'on and plays A, B and C on the pad')
    con = m.part('saturn', (0, 0, -1))
    con.box((-18, 0, -15), (18, 1, 13), '#18181C' if mid == 'saturn' else '#C8C7C1', name='sat_plinth')
    front = [R(14, 4, 5, 2, '#0A0A0C'), R(21, 4, 5, 2, '#0A0A0C'), H(14, 6, 5, 'base+0.8'), H(21, 6, 5, 'base+0.8')]
    if mid == 'saturnjp':
        front.append(T(3, 2, 'SEGA', look['ink'], tiny=True))
    sides = {'right': [VENTS(4, 2, 22, 4, 'base-1.2', period=2, vertical=True)]} if look['vents'] else {}
    con.box((-20, 1, -17), (20, 9, 15), look['body'], name='sat_body', front=front,
            top=[R(1, 28, 38, 3, look['band']), H(3, 30, 4, look['ink']), H(31, 30, 5, look['ink'])], **sides)
    deck = [R(10, 1, 20, 2, '#0A0A0C'), H(11, 2, 18, look['flap']), C(20, 15, 9.5, 'base-1'),
            C(20, 15, 1.6, '#9A9AA2')]
    if mid == 'saturn':
        deck.append(T(2, 24, 'SEGA', look['ink'], tiny=True))
    con.box((-20, 9, -17), (20, 10.5, 11), look['body'], name='sat_deck', top=deck)
    # the lid: a rounded dome over the well, hinged at its back, the planet and the name on it
    lid = con.part('sat_lid', (0, 10.5, -13))
    logo = [H(2, 5, 20, 'base+0.7'), C(12, 9, 1.8, look['ink']), H(8, 9, 9, look['ink']), T('c', 13, 'SATURN',
            look['ink'], tiny=True), H(9, 19, 1, 'base-1'), H(11, 19, 1, 'base-1'), H(13, 19, 1, 'base-1')]
    if mid == 'saturnjp':
        logo = [R(3, 2, 18, 5, '#5E6678'), H(4, 3, 7, '#8A94A8'), C(12, 10, 1.8, '#3A4A8A'), H(8, 10, 9, '#3A4A8A'),
                T('c', 13, 'SATURN', look['ink'], tiny=True), H(6, 17, 12, '#C8307E')]
    rounded(lid, 'sat_lid', (-15, 10.52, -13), (15, 12.52, 9), look['lid'], cut=3, top=logo,
            bottom='#16161C' if mid == 'saturn' else '#B4B3AD')
    disc = silver_disc(con, 'sat_disc', 0, 10.56, -2, label=('#3A6AD0', '#F0F0F0'))
    btn = {k: parts.button(con, f'sat_{k}', (x - w / 2, 9.02, 12), (x + w / 2, 9.6, 13.8), look[k], top=[H(1, 0, w - 2, 'base+1')])
           for k, x, w in (('power', -14, 4), ('open', 0, 6), ('reset', 14, 4))}
    lx = look['lamp_x']
    lamp = parts.light(con, 'sat_lamp', (lx, 0, 12.4), (lx + 1, 9, 13.4), look['lamp'], face='top')
    pad = saturn_pad(m, -13, 24, look)

    c = m.clip('focused', 5.0)
    anticipate(c, con, 0.0, 0.3, 0.05)
    c.press(btn['open'], 0.12, depth=0.4)
    c.swing(lid, 0.3, 2.3, (-72, 0, 0), hold=0.9)
    c.pop(disc, 0.75, 1.1, (0, 13, 0), spin=(0, 0, 360))
    c.squash(disc, 1.85, 0.3, 0.3)
    c.squash(con, 2.6, 0.08, 0.35)
    c.press(btn['power'], 2.8, depth=0.4)
    if mid == 'saturn':
        c.show(lamp, [(2.9, 3.1), (3.25, 3.45), (3.6, 3.75), (3.9, 4.3), (4.45, 4.6)], lamp.out)
    else:
        c.show(lamp, [(2.9, 4.8)], lamp.out)
    c.press(pad.start, 3.0, depth=0.3)
    c.path(pad.dpad, 3.15, 1.0, [(0, 0, 12), (-12, 0, 0), (0, 0, -12)], channel='rotation')
    for b, t in ((pad.a, 3.3), (pad.b, 3.5), (pad.c, 3.7), (pad.c, 3.95), (pad.b, 4.1)):
        c.press(b, t, depth=0.5, dur=0.15)
    c.wiggle(pad, 3.2, 1.0, amp=(0, 6, 0), cycles=2)
    c.hop(pad, 4.3, dur=0.55, height=3, squash=0.15)
    return m


# -- the Dreamcast: the European one, and the same with the orange swirl of North America and Japan ----------------
SWIRL = ['..###.', '.#...#', '#..#.#', '#.#..#', '#..##.', '.#....']
DC_WHITE = '#E4E4E0'


def dc_controller(parent, cx, cz, swirl):
    """The Dreamcast controller lying on the table, a VMU in its slot showing a little ship: its stick, D-pad and
    A B X Y. Returns its part, with .vmu, .stick, .dpad and .buttons (A, B, X, Y)."""
    pad = parent.part('pad', (cx, 0, cz))
    pad.box((cx - 10, 0, cz - 6), (cx + 10, 3.2, cz + 3), DC_WHITE, name='pad_body',
            top=[R(6, 0, 8, 6, 'base-0.9'), S(9, 7, ['###', '.#.'], {'#': '#A8A8AE'})])
    for side in (-1, 1):
        x0, x1 = sorted((cx + side * 4.5, cx + side * 10))
        pad.box((x0, 0, cz + 3), (x1, 2.9, cz + 8), DC_WHITE, name='pad_grip')
        x0, x1 = sorted((cx + side * 5.5, cx + side * 9.5))
        pad.box((x0, 0, cz + 8), (x1, 2.5, cz + 10), DC_WHITE, name='pad_tip')
    vmu = pad.part('pad_vmu', (cx, 3.22, cz - 3.3))
    vmu.box((cx - 3, 3.22, cz - 5.8), (cx + 3, 4.3, cz - 0.8), '#EDEDEA', name='pad_vmu_body',
            top=[R(1, 1, 4, 3, '#8AA88A'), S(2, 1, ['.#.', '###', '#.#'], {'#': '#203A28'})],
            front=[H(2, 0, 2, swirl)])
    stick = parts.stick(pad, 'pad_stick', cx - 6.5, 3.22, cz - 3.2, colour='#C8C8C4', cap='#D4D4D0', w=3)
    dpad = parts.cross(pad, 'pad_dpad', cx - 6, 3.22, cz + 1.6, size=5, h=0.5, colour='#C4C4C0')
    buttons = [parts.button(pad, f'pad_{k}', (cx + x - 0.9, 3.22, cz + z - 0.9), (cx + x + 0.9, 3.8, cz + z + 0.9), col,
                            top=[P(0, 0, 'base+1.4')])
               for k, x, z, col in (('a', 6.5, 0.6, '#D8383A'), ('b', 8.5, -1.4, '#3A6AD8'), ('x', 4.5, -1.4, '#F0C830'),
                                    ('y', 6.5, -3.4, '#3AAA4A'))]
    pad.vmu, pad.stick, pad.dpad, pad.buttons = vmu, stick, dpad, buttons
    return pad


@card('dreamcast', 'dreamcastnajp')
def dreamcast(mid):
    eu = mid == 'dreamcast'
    swirl = '#2A5AD8' if eu else '#E8641C'
    m = Model(mid, 'Dreamcast' if eu else 'Dreamcast (NA/JP)', TABLE,
              note=('the European Dreamcast with its blue swirl' if eu else
                    'the Dreamcast of North America and Japan, its swirl orange') +
              ', its controller with a VMU in front; its focused clip presses OPEN, flings the lid up, spins a GD-ROM '
              'out of the well and back, shuts it and lights the power lamp, then hops the VMU out of the controller '
              'in a turn and plays on A, B, X and Y')
    con = m.part('dreamcast', (0, 0, 0))
    con.box((-14, 0, -13), (14, 2, 13), '#CACAC6', name='dc_base')
    ports = [R(3, 4, 28, 5, 'base-0.7')] + [R(4 + 7 * k, 5, 5, 3, '#A6A6AA') for k in range(4)] + \
            [R(5 + 7 * k, 6, 3, 1, '#55555C') for k in range(4)] + [T('c', 1, 'SEGA', '#7A88B4', tiny=True)]
    corners = [P(1, 1, 'base-0.8'), P(2, 2, 'base-0.8'), P(32, 1, 'base-0.8'), P(31, 2, 'base-0.8')] + \
              [P(1, 6 + 3 * k, 'base-0.7') for k in range(4)] + [P(32, 6 + 3 * k, 'base-0.7') for k in range(4)] + \
              [C(17, 15, 11, 'base-0.9'), C(17, 15, 1.6, '#9A9AA2')]
    con.box((-17, 2, -16), (17, 11, 16), DC_WHITE, name='dc_body', front=ports, top=corners,
            right=[VENTS(9, 2, 14, 5, 'base-1', period=2, vertical=True)])
    lid = con.part('dc_lid', (0, 11, -15))
    plate(lid, 'dc_lid', 0, 11.02, -1, 28, 28, DC_WHITE, h=1.2,
          top=[S('c', 4, SWIRL, {'#': swirl}), H(7, 12, 6, '#8A8A96'), S('c', 17, ['#####', '.###.', '..#..'], {'#': '#B0B0B6'})],
          groove='base-1', bottom='#CFCFCA')
    disc = silver_disc(con, 'dc_disc', 0, 11.04, -1, label=('#2A9A5A', '#F0F0F0'))
    power = parts.button(con, 'dc_power', (-15.5, 11.02, 11), (-11.5, 11.6, 15), '#CFCFCB', top=[H(1, 0, 2, 'base+1')])
    opener = parts.button(con, 'dc_open', (11.5, 11.02, 11), (15.5, 11.6, 15), '#CFCFCB', top=[H(1, 0, 2, 'base+1')])
    lamp = parts.light(con, 'dc_lamp', (-10.8, 0, 13), (-10, 11, 13.8), '#FF9A2A', face='top')
    pad = dc_controller(m, -16, 25, swirl)

    c = m.clip('focused', 5.4)
    c.press(opener, 0.0, depth=0.4)
    c.swing(lid, 0.15, 2.4, (-72, 0, 0), hold=1.0)
    c.pop(disc, 0.55, 1.15, (0, 12, 0), spin=(0, 720, 0))
    c.squash(disc, 1.7, 0.3, 0.3)
    c.squash(con, 2.55, 0.08, 0.35)
    c.press(power, 2.75, depth=0.4)
    c.show(lamp, [(2.85, 5.3)], lamp.out)
    c.pop(pad.vmu, 3.0, 1.0, (0, 9, 0), spin=(0, 360, 0))
    c.squash(pad, 4.0, 0.12, 0.35)
    c.curve(pad.stick, 'rotation', 3.1, 0.9, lambda u: (14 * math.sin(2 * math.pi * u), 0, 14 * math.sin(4 * math.pi * u)))
    for k, b in enumerate(pad.buttons):
        c.press(b, 4.2 + 0.15 * k, depth=0.45, dur=0.15)
    c.wiggle(pad, 4.15, 0.9, amp=(0, 7, 0), cycles=2)
    return m


# -- the SG-1000 and its SJ-200 joystick ---------------------------------------------------------------------------
@card('sg-1000')
def sg1000(mid):
    m = Model(mid, 'SG-1000', TABLE, note='the first SG-1000 in white, its blue and silver label across the front and '
              'a cartridge in its slot, its SJ-200 joystick in front; its focused clip twirls the stick and fires the '
              'red buttons, flips the cartridge out end over end and back, lights the power lamp and presses HOLD')
    white, blue, red = '#E8E6DF', '#2A4AB0', '#D23A2E'
    con = m.part('sg1000', (0, 0, 0))
    band = [R(1, 13, 44, 11, blue), R(2, 14, 42, 5, '#C6CAD2'), T('c', 14, 'SEGA', blue), H(2, 19, 42, red),
            H(4, 21, 12, red), H(18, 21, 22, '#F0F0F0'), P(22, 25, '#5A1A14')]
    con.box((-23, 0, -13), (23, 5, 13), white, name='sg_lower', top=band,
            front=[R(30, 1, 5, 2, '#3A3A40'), H(30, 3, 5, 'base-0.6')], right=[R(10, 1, 4, 2, '#3A3A40')])
    well = [R(16, 2, 14, 9, '#9A9CA4'), R(18, 5, 10, 2, '#1A1A1E')] + \
           [VENTS(x, 2, 9, 8, 'base-0.9', period=2) for x in (3, 34)]
    con.box((-23, 5, -13), (23, 8, 0), white, name='sg_upper', top=well, front=[H(1, 1, 44, 'base-0.5')])
    cart = con.part('sg_cart', (0, 5, -6))
    cart.box((-6, 4.5, -7.2), (6, 15, -4.8), '#2A2A30', name='sg_cart_shell',
             front=[ART(1, 1, 10, 6, sky='#2A7A4A', moon='#F0F0B0', land='#10281A', title='#F05A2A')],
             top=[H(1, 1, 10, 'base-1')])
    hold = parts.button(con, 'sg_hold', (12, 5.02, 10.4), (17, 5.6, 12.4), red, top=[H(1, 0, 3, 'base+1')])
    lamp = parts.light(con, 'sg_lamp', (-1, 0, 12), (0, 5, 12.8), '#FF3A2A', face='top')
    # the SJ-200: a long grey body, a ball-top stick near its left end and a red button either side of that end
    joy = m.part('sj200', (-12, 0, 20))
    joy.box((-20, 0, 17), (-4, 2.6, 23), '#80828A', name='sj_body',
            top=[R(1, 1, 14, 4, '#5E6068'), R(9, 2, 5, 2, blue), C(4, 3, 2.4, '#4A4C52')])
    stick = joy.part('sj_stick', (-16, 2.6, 20))
    stick.box((-16.5, 2.6, 19.5), (-15.5, 7, 20.5), '#1A1A1E', rim=False, name='sj_shaft')
    stick.box((-17.2, 6.4, 18.8), (-14.8, 8.4, 21.2), '#1E1E22', rim=False, name='sj_ball', top=[P(0, 0, 'base+1.6')])
    fire = parts.button(joy, 'sj_fire', (-19.6, 0.6, 23), (-16.8, 2.2, 23.6), red, front=[H(0, 0, 3, 'base+1')])
    fire2 = parts.button(joy, 'sj_fire2', (-19.6, 0.6, 16.4), (-16.8, 2.2, 17), red)

    c = m.clip('focused', 4.6)
    c.curve(stick, 'rotation', 0.0, 1.4, lambda u: (16 * math.sin(2 * math.pi * 2 * u) * math.sin(math.pi * u), 0,
                                                    16 * math.cos(2 * math.pi * 2 * u) * math.sin(math.pi * u)))
    c.presses(fire, (0.2, 0.7), depth=0.4, axis=(0, 0, -1))
    c.presses(fire2, (0.45,), depth=0.4, axis=(0, 0, 1))
    anticipate(c, con, 0.35, 0.25, 0.06)
    c.pop(cart, 0.55, 1.1, (0, 15, 0), spin=(360, 0, 0))
    c.squash(con, 1.65, 0.1, 0.4)
    c.show(lamp, [(1.8, 4.5)], lamp.out)
    c.press(hold, 2.15, depth=0.4)
    c.hop(joy, 2.45, dur=0.5, height=2.5, squash=0.15)
    c.hop(joy, 2.95, dur=0.5, height=3.5, squash=0.15)
    c.curve(stick, 'rotation', 2.5, 1.0, lambda u: (0, 0, 22 * math.sin(2 * math.pi * 2 * u) * (1 - u)))
    c.presses(fire, (3.0, 3.3), depth=0.4, axis=(0, 0, -1))
    c.presses(fire2, (3.15,), depth=0.4, axis=(0, 0, 1))
    c.wiggle(con, 3.7, 0.7, amp=(0, 4, 0), cycles=2)
    return m


# -- the Master System, the first model, and its Control Pad --------------------------------------------------------
@card('mastersystem')
def mastersystem(mid):
    m = Model(mid, 'Master System', TABLE, note='the first Master System in black and red, a cartridge in its slot, '
              'its Control Pad in front; its focused clip presses POWER, spits a Sega Card out of the card slot to '
              'flip in the air and slides it back in, then plays 1 and 2 on the pad and presses PAUSE')
    black, red = '#1E1E24', '#D0232C'
    con = m.part('sms', (0, 0, 0))
    con.box((-25, 0, -11), (25, 5, 11), black, name='sms_lower',
            top=[H(1, 19, 48, red), H(1, 20, 48, 'base-0.6')],
            front=[R(3, 0, 6, 1, red), R(20, 2, 5, 2, '#0A0A0C'), R(27, 2, 5, 2, '#0A0A0C'), H(20, 1, 12, '#9A9AA2'),
                   R(37, 1, 10, 2, '#060608'), H(37, 3, 10, 'base+0.8')],
            right=[VENTS(3, 1, 16, 3, 'base-1.2', period=2, vertical=True)])
    panel = [R(29, 9, 16, 7, red), H(30, 11, 6, '#F0F0F0'), V(36, 11, 3, '#F0F0F0'), H(36, 13, 6, '#F0F0F0'),
             S(31, 13, ['#..', '##.', '###'], {'#': '#101012'}), R(39, 10, 4, 2, '#101012'),
             T(5, 6, 'SEGA', '#F0F0F0'), H(20, 8, 7, '#D8D8DE'), H(28, 6, 18, 'base+0.5')]
    con.box((-25, 5, -11), (25, 7.5, 7), black, name='sms_upper', top=panel,
            right=[VENTS(2, 0, 14, 2, 'base-1.2', period=2, vertical=True)])
    con.box((4, 7.5, -10), (20, 9.2, -3), '#26262E', name='sms_slot', top=[SLOT(1, 2, 14, 2), H(1, 5, 14, 'base-0.8')])
    con.box((5, 7.52, -2.6), (11, 7.9, -1.2), '#2A2A32', rim=False, name='sms_reset')
    pause = parts.button(con, 'sms_pause', (13, 7.52, -2.6), (19, 7.9, -1.2), '#2A2A32')
    power = parts.button(con, 'sms_power', (-21.5, 1, 10.4), (-16.5, 3.6, 11.6), '#2A2A32', front=[H(1, 0, 3, 'base+1')])
    cart = con.part('sms_cart', (12, 7.5, -6.5))
    cart.box((5, 7, -7.6), (19, 17, -5.4), '#2A2A30', name='sms_cart_shell',
             front=[ART(1, 1, 12, 6, sky='#6A2AA0', moon='#F8C8F0', land='#1A0A2A', title='#40E0F0', band='#E8E8EE', ink='#D0232C')],
             top=[H(1, 1, 12, 'base-1')])
    card_ = con.part('sms_card', (17, 2.5, 6))
    card_.box((12.5, 2.2, 0.5), (21.5, 2.8, 10.9), '#E8E8EE', rim=False, name='sms_card_body',
              top=[ART(1, 1, 7, 7, sky='#C8302A', moon='#F8E060', land='#2A1A3A', title='#F0F0F0'), R(1, 8, 7, 2, '#2A5AD8')],
              flat=('front', 'back', 'left', 'right', 'bottom'))

    pad = m.part('pad', (-12, 0, 20))
    pad.box((-20, 0, 16.5), (-4, 2.4, 23.5), '#1C1C22', name='pad_body',
            top=[R(1, 1, 6, 5, '#2C2C34'), R(8, 5, 7, 1, red),
                 R(9, 2, 2, 2, '#121216'), R(12, 2, 2, 2, '#121216')])
    dpad = parts.cross(pad, 'pad_dpad', -16, 2.42, 20, size=5, h=0.5, colour='#3A3A42')
    one = parts.button(pad, 'pad_1', (-10.8, 2.42, 18.8), (-9.2, 3.0, 20.4), '#30303A', top=[P(0, 0, 'base+1.4')])
    two = parts.button(pad, 'pad_2', (-7.8, 2.42, 18.8), (-6.2, 3.0, 20.4), '#30303A', top=[P(0, 0, 'base+1.4')])

    c = m.clip('focused', 4.8)
    c.press(power, 0.05, depth=0.5, axis=(0, 0, -1))
    c.squash(con, 0.2, 0.06, 0.35)
    c.slide(card_, 0.4, 2.3, (0, 0, 11), hold=1.3)
    c.pop(card_, 0.95, 0.95, (0, 7, 0), spin=(360, 0, 0))
    c.path(dpad, 2.4, 1.4, [(0, 0, 12), (12, 0, 0), (0, 0, -12), (-12, 0, 0)], channel='rotation')
    for k in range(6):
        c.press(one if k % 2 else two, 2.5 + 0.16 * k, depth=0.45, dur=0.13)
    c.shake(pad, 2.5, 1.0, amp=(0.25, 0, 0.15), cycles=7)
    c.press(pause, 3.65, depth=0.3)
    c.pop(cart, 3.85, 0.7, (0, 3.5, 0))
    c.hop(pad, 4.0, dur=0.55, height=2.5, squash=0.15)
    return m


# paint's 'space' screen puts its star colour into the canvas as it's given, so it must be an RGB tuple
STAR = (255, 255, 255)


# -- the Game Gear, standing up -------------------------------------------------------------------------------------
@card('gamegear')
def gamegear(mid):
    m = Model(mid, 'Game Gear', UPRIGHT, note='the black Game Gear standing up, a cartridge in its back; its focused '
              'clip flips the cartridge out and back in, slides the power on and lights its lamp, then flies a ship '
              'across the screen while 1 and 2 fire and the Game Gear leans into every turn')
    black = '#26262C'
    body = m.part('body', (0, 0, 0))
    face = [R(9, 2, 24, 19, '#0C0C10'), SCREEN(14, 4, 14, 12, 'space', bg='#14206A', planet='#E0803A', star=STAR),
            P(10, 4, '#D83A3A'), P(11, 4, '#3AAA4A'), P(12, 4, '#3A6AD8'), H(10, 6, 3, '#E8E8EE'), H(10, 8, 3, '#E8E8EE'),
            P(11, 11, '#3A1010'), H(29, 6, 3, '#E8E8EE'), H(29, 8, 3, '#3AB8A8'), H(29, 9, 2, '#3AB8A8'),
            H(29, 10, 3, '#3AB8A8')]
    body.box((-21, 1, -4), (21, 26, 4), black, name='gg_core', front=face,
             top=[R(2, 2, 8, 2, 'base-0.8')])
    body.box((-25, 3, -4), (-21, 24, 4), black, name='gg_grip_l',
             front=[DOTS(1, 13, 3, 5, '#0A0A0C')])
    body.box((21, 3, -4), (25, 24, 4), black, name='gg_grip_r')
    body.box((-19, 0, -4), (19, 1, 4), black, name='gg_foot')
    body.box((-19, 26, -4), (19, 27, 4), black, name='gg_brow')
    body.box((-24, 1.5, -3.6), (-21, 3, 3.6), black, name='gg_corner_l')
    body.box((21, 1.5, -3.6), (24, 3, 3.6), black, name='gg_corner_r')
    dpad = parts.cross(body, 'gg_dpad', -16.5, 15, 4, size=6, h=0.7, colour='#18181C', flat=False)
    one = parts.button(body, 'gg_1', (13, 10, 4), (15.4, 12.4, 4.7), '#16161A', front=[P(0, 0, 'base+1.5')])
    two = parts.button(body, 'gg_2', (16.5, 12.5, 4), (18.9, 14.9, 4.7), '#16161A', front=[P(0, 0, 'base+1.5')])
    start = parts.button(body, 'gg_start', (14, 18.2, 4), (15.6, 19.8, 4.6), '#3A5AD0', front=[P(0, 0, 'base+1.5')])
    lamp = parts.light(body, 'gg_lamp', (-10, 14, 0), (-9, 15, 4), '#FF2A1A')
    power = parts.button(body, 'gg_power', (-19, 27.02, -1), (-16, 27.7, 1.4), '#3A3A42')
    cart = parts.cartridge(body, 'gg_cart', (-8, 17, -3.8), (8, 30, -1.4), '#2A2A30', label_face='back',
                           label={'art': ('#E05A2A', '#F8E060', '#3A2A6A')}, pivot=(0, 23.5, -2.6))
    ship = parts.pixels(body, 'gg_ship', 'ship', {'#': '#F0F0F0'}, -6, 17, 4.0)

    c = m.clip('focused', 4.8)
    anticipate(c, body, 0.0, 0.25, 0.05)
    c.pop(cart, 0.2, 1.1, (0, 14, 0), spin=(360, 0, 0))
    c.squash(body, 1.3, 0.1, 0.4)
    c.tween(power, 'position', 1.5, 0.12, (2.5, 0, 0))
    c.show(lamp, [(1.6, 4.5)], lamp.out)
    c.press(start, 1.8, depth=0.4, axis=(0, 0, -1))
    c.path(ship, 2.0, 1.9, [(3, 3, 0), (7, -2, 0), (10, 2, 0), (6, -4, 0), (2, 1, 0)])
    for k in range(6):
        c.press(one if k % 2 else two, 2.1 + 0.28 * k, depth=0.5, dur=0.14, axis=(0, 0, -1))
    # two of the shots hit: a star pops out over the ship each time
    star = parts.item(body, 'gg_star', 'star', {'#': '#F8E040'}, -3.5, 14.5, 0)
    for t in (2.38, 3.22):
        x, y, _ = c.value(ship, 'position', t + 0.1)
        c.pop_out(star, t + 0.05, 0.55, (x, y + 6, 7.3))
    c.curve(dpad, 'rotation', 2.0, 1.9, lambda u: (10 * math.sin(2 * math.pi * 2 * u), 10 * math.sin(2 * math.pi * 3 * u), 0))
    c.curve(body, 'rotation', 2.0, 1.9, lambda u: (0, 0, 7 * math.sin(2 * math.pi * 2 * u) * math.sin(math.pi * u)))
    c.tween(power, 'position', 4.3, 0.12, (-2.5, 0, 0))
    c.hop(body, 4.05, dur=0.6, height=3, squash=0.12)
    return m


# -- the Sega Pico: the Western one, open, a Storyware book in its lid and the Magic Pen on its pad ----------------
def page(x0, w, h, sky, sun, land, figure):
    """A storybook page's paint, w x h: a picture (a sky, a sun, a hill and a figure) over two lines of text."""
    return [R(x0 + 1, 1, w - 2, h - 6, sky), C(x0 + w * 0.7, 3.5, 1.6, sun), R(x0 + 1, h - 9, w - 2, 4, land),
            S(x0 + 3, h - 13, ['.#.', '###', '.#.', '#.#'], {'#': figure}), H(x0 + 2, h - 4, w - 5, '#8A8A96'),
            H(x0 + 2, h - 2, w - 8, '#8A8A96')]


@card('segapico')
def segapico(mid):
    m = Model(mid, 'Sega Pico', DESK, note='the Western Sega Pico in teal and purple, open, a Storyware book in its lid '
              'and the Magic Pen on its drawing pad; its focused clip twirls the pen up off the pad, taps the pad as '
              'the big red button is pressed, turns the book\'s page over and back, and wobbles the lid with delight')
    teal, purple, navy = '#2DB3AC', '#5B3FA6', '#2E2A70'
    base = m.part('pico', (0, 0, 0))
    base.box((-24, 0, -12), (24, 4, 14), purple, name='pico_base',
             top=[R(0, 0, 48, 26, teal), R(5, 12, 9, 2, 'base-0.6'), H(1, 25, 46, 'base-0.8')],
             front=[R(18, 1, 12, 2, 'base-0.6')])
    base.box((-6, 4, -8), (21, 4.4, 12), navy, rim=False, name='pico_pad', top=[DOTS(1, 1, 26, 19, 'base+0.8', period=3)])
    for k, col in enumerate(('#2A62D8', '#E03A2E', '#F0C828', '#3AAA48')):
        x = -21.5 + 2.4 * k
        base.box((x, 4, 7), (x + 1.8, 4.6, 8.8), col, rim=False, name='pico_key', top=[P(0, 0, 'base+1.4')])
    red = parts.button(base, 'pico_red', (-19.5, 4, -1), (-13.5, 5.4, 5), '#E03A2E', top=[C(3, 3, 2.4, 'base+0.6')])
    pen = base.part('pico_pen', (8, 4.4, 6))
    pen.box((2, 4.42, 5.5), (12, 5.42, 6.5), '#D83A2E', rim=False, name='pico_pen_body',
            top=[R(0, 0, 3, 1, '#F0C828')])
    pen.box((12, 4.62, 5.7), (14, 5.22, 6.3), '#F4F0E6', rim=False, name='pico_pen_tip')
    # the lid, built standing up and leant back on its hinge; the book in it, its right page a part of its own
    lid = base.part('pico_lid', (0, 4, -12), rot=(-12, 0, 0))
    lid.box((-22, 4, -14.5), (22, 30, -12), purple, name='pico_lid_frame',
            front=[R(1, 1, 42, 24, 'base+0.4')], back=[R(0, 0, 44, 26, teal), T('c', 9, 'PICO', '#F0C828'),
                                                     H(18, 16, 8, '#2A3A9A')])
    book = [R(0, 0, 36, 20, '#F4F0E6'), V(17, 0, 20, '#B8B4AA'), V(18, 0, 20, '#D8D4CA')] + \
        page(0, 18, 20, '#7AC8F0', '#F8D040', '#5AB048', '#D83A2E') + page(18, 18, 20, '#F8C070', '#F04A3A', '#3A7AC8', '#3AAA48')
    lid.box((-18, 7, -12), (18, 27, -11.2), '#F4F0E6', rim=False, name='pico_book', front=book,
            flat=('left', 'right', 'top', 'bottom', 'back'))
    leaf = lid.part('pico_page', (0, 17, -10.98))
    leaf.box((0, 8, -11.18), (17, 26, -10.78), '#F4F0E6', rim=False, name='pico_page_leaf',
             front=page(0, 17, 18, '#F0A8C8', '#F8E060', '#8A5AC8', '#2A62D8'),
             back=[R(0, 0, 17, 18, '#F4F0E6')] + page(0, 17, 18, '#A8E070', '#F8D040', '#3A8A3A', '#E07A2A'),
             flat=('left', 'right', 'top', 'bottom'))

    c = m.clip('focused', 5.0)
    c.hop(pen, 0.1, dur=0.9, height=7, squash=0.1, spin=(0, 360, 0))
    for t in (1.15, 1.4, 1.65):
        c.press(pen, t, depth=0.5, dur=0.16)
    c.press(red, 1.3, depth=0.8)
    c.squash(base, 1.35, 0.05, 0.3)
    # the page lands on the left one and bounces back off it: overshooting, it would swing through the book
    c.tween(leaf, 'rotation', 1.9, 0.8, (0, -180, 0), ease=lambda u: 1 - abs(1 - out_back(u)))
    c.tween(leaf, 'rotation', 3.3, 0.8, (0, 180, 0), ease='inout')
    c.path(pen, 2.0, 1.1, [(2, 1.5, 0), (-2, 1.5, -1), (0, 1, 0)])
    c.wiggle(lid, 4.15, 0.8, amp=(5, 0, 0), cycles=2)
    c.hop(base, 4.2, dur=0.5, height=1.5, squash=0.08)
    return m
