"""The launcher's own collections: Favourites, Recently played and All games."""
import math

from craft import TABLE, EMBLEM, H, R, T, V, VENTS, Model, parts
from systems import card
from systems.engines import ALL, GAME, add_blocks, disc_rows


@card('favourites')
def favourites(mid):
    m = Model(mid, 'Favourites', EMBLEM, note='a chunky gold star; its focused clip leaps it into a spin and '
              'scatters sparkles')
    # 36 pixels across, so its pixels are the size of the other cards'
    star = parts.raster(parts.star_polygon(18, 18.9, 18.3, 7.5), 36, 36)
    body = m.part('body', (0, 0, 0))
    gold = parts.emblem(body, 'star', star, {'#': '#E8B420'}, -18, 36, -4, 7, pivot=(0, 2, 0), bevel=1.5)
    sparks = []
    for k, (x, y) in enumerate(((-19.5, 31.5), (16.5, 36), (21, 10.5), (-21, 9))):
        s = body.part(f'spark{k}', (x, y, 0))
        for frm, to in (((x - 0.75, y - 2.25), (x + 0.75, y + 2.25)), ((x - 2.25, y - 0.75), (x - 0.75, y + 0.75)),
                        ((x + 0.75, y - 0.75), (x + 2.25, y + 0.75))):
            s.box(frm + (-0.75,), to + (0.75,), '#FFF4B0', rim=False, flat=ALL)
        sparks.append(s)
    c = m.clip('focused', 3.2)
    c.hop(gold, 0.1, dur=1.1, height=10, squash=0.2, spin=(0, 360, 0))
    for k, s in enumerate(sparks):
        t = 0.9 + 0.12 * k
        c.curve(s, 'scale', t, 0.8, lambda u: (0.9 * math.sin(math.pi * u),) * 3)
        c.turn(s, t, 0.8, (0, 0, 360 if k % 2 else -360))
    c.wiggle(gold, 2.1, 0.9, amp=(0, 0, 9), cycles=2)
    return m


@card('recently_played')
def recently_played(mid):
    m = Model(mid, 'Recently played', EMBLEM, note='a red twin-bell alarm clock on splayed feet, its hands at ten past '
              'ten; its focused clip rings it: the hammer rattles between the bells, the clock jitters about and its '
              'hands whirl round, then a last jump and a wobble')
    red, chrome, cream, ink = '#D83A3A', '#D0D4DA', '#F4EAD0', '#1E1E24'
    cy, r = 19, 15

    def dial(x, y, z):
        d = math.hypot(x, y - cy)
        if d > 13:
            return None
        if d > 11.5:
            return chrome
        a = math.degrees(math.atan2(y - cy, x)) % 30
        if d > 9 and (a < 3.5 or a > 26.5):
            return ink
        return cream
    clock = m.part('clock', (0, 0, 0))
    for side in (-1, 1):
        clock.box((side * 8 - 1.5, 0, -2), (side * 8 + 1.5, 6, 2), chrome, rot=(0, 0, side * 22),
                  origin=(side * 8, 6, 0), name=f'foot{side}')
    body = clock.part('body', (0, cy, 0))
    add_blocks(body, disc_rows(r), {'#': red}, -r, cy + r, -5, 10, paint=dial, tag='case')
    bells = []
    for side in (-1, 1):
        bell = clock.part(f'bell{side}', (side * 8, cy + r - 1, 0), rot=(0, 0, -side * 28))
        bx, by = side * 8, cy + r - 1
        bell.box((bx - 0.75, by, -0.75), (bx + 0.75, by + 3, 0.75), chrome, rim=False, name=f'bell{side}_post')
        bell.box((bx - 5, by + 3, -5), (bx + 5, by + 6, 5), chrome, name=f'bell{side}_rim')
        bell.box((bx - 4, by + 6, -4), (bx + 4, by + 8, 4), chrome, name=f'bell{side}_dome')
        bell.box((bx - 2, by + 8, -2), (bx + 2, by + 9, 2), chrome, name=f'bell{side}_crown')
        bell.box((bx - 0.75, by + 9, -0.75), (bx + 0.75, by + 10.5, 0.75), chrome, rim=False, name=f'bell{side}_knob')
        bells.append(bell)
    hammer = clock.part('hammer', (0, cy + r, 0))
    hammer.box((-0.5, cy + r, -0.5), (0.5, cy + r + 5, 0.5), ink, rim=False, name='hammer_arm')
    hammer.box((-1.25, cy + r + 4.5, -1.25), (1.25, cy + r + 7, 1.25), chrome, rim=False, name='hammer_head')
    hands = []
    # ten past ten: the hour hand turned 60 degrees anticlockwise from twelve, the minute hand 60 clockwise
    for k, (length, angle, w) in enumerate(((7, 60, 1.4), (10, -60, 1.0))):
        hand = clock.part(f'hand{k}', (0, cy, 5.2))
        hand.box((-w / 2, cy - 1, 5.05 + 0.3 * k), (w / 2, cy + length, 5.35 + 0.3 * k), ink, rim=False, flat=ALL,
                 rot=(0, 0, angle), origin=(0, cy, 5.2), name=f'hand{k}_arm')
        hands.append(hand)
    clock.box((-1, cy - 1, 5.6), (1, cy + 1, 6.0), chrome, rim=False, name='hand_cap')

    c = m.clip('focused', 4.4)
    c.squash(clock, 0.05, 0.08, 0.3)
    c.curve(hammer, 'rotation', 0.3, 2.0, lambda u: (0, 0, 32 * math.sin(2 * math.pi * 14 * u) * min(1, 6 * (1 - u))))
    for k, bell in enumerate(bells):
        c.shake(bell, 0.32 + 0.03 * k, 2.0, amp=(0.5, 0.3, 0), cycles=12)
    # notes fly off the bells while they ring, one side then the other
    for side, times in ((1, (0.4, 1.4)), (-1, (0.9, 1.9))):
        note = parts.item(clock, f'note{side}', 'note', {'#': '#FFFFFF'}, side * 4, 22, 0)
        for t in times:
            c.pop_out(note, t, 0.8, (side * 14, 12, 0), spin=(0, 0, 0))
    for k in range(5):
        c.hop(clock, 0.35 + 0.38 * k, dur=0.36, height=1.4, squash=0.08)
    c.wiggle(clock, 0.3, 2.0, amp=(0, 0, 7), cycles=5)
    c.path(clock, 0.3, 2.0, [(-2, 0, 1), (1, 0, 0), (2, 0, -1), (-1, 0, 0)])
    c.turn(hands[1], 0.4, 2.2, (0, 0, -720))
    c.turn(hands[0], 0.4, 2.2, (0, 0, -360))
    c.hop(clock, 2.55, dur=0.85, height=7, squash=0.22)
    c.wiggle(body, 3.4, 0.9, amp=(0, 0, 6), cycles=2)
    return m


@card('all_games')
def all_games(mid):
    m = Model(mid, 'All games', TABLE, note="an untidy pile of made-up games' boxes: a cartridge box, a DVD case, a "
              "jewel case and a little box on top, another leaning against them and two cartridges in front; its "
              "focused clip hops the top box off end over end and lands it back, then tips the leaning box until it "
              "nearly falls")
    pile = m.part('pile', (0, 0, 0))
    big = ((-16, 0, -11), (16, 6, 11))
    pile.box(*big, '#3A5AC8', name='cart_box',
             top=[R(1, 1, 30, 20, '#1A1A2E'), GAME(2, 2, 28, 16, 'platform', ('#141428', '#5C94FC', '#FFFFFF',
                                                                             '#C84C0C', '#3CB043', '#FFE070')),
                  T(3, 3, 'SKYRUN', '#FFFFFF')],
             front=[R(0, 0, 32, 6, '#E8E4D8'), R(1, 1, 6, 4, '#D83A3A'), T(8, 1, 'SKYRUN', '#1A1A2E')],
             right=[R(0, 0, 22, 6, '#3A5AC8'), H(1, 2, 20, '#E8E4D8')])
    dvd = pile.part('dvd', (0, 6, 0), rot=(0, 14, 0))
    dvd.box((-10, 6, -14), (10, 8.5, 14), '#1E3A8A', name='dvd_case',
            top=[R(1, 1, 18, 26, '#0A0A1A'), GAME(2, 2, 16, 18, 'shooter', ('#0A0820', '#C8D0FF', '#FF5A8A', '#5AE0FF',
                                                                           '#FFE04A', '#FFFFFF')),
                 T(3, 21, 'ROBO', '#FFE04A'), H(3, 0, 14, '#5AE0FF')],
            front=[H(1, 1, 18, '#5AE0FF')], right=[R(0, 0, 28, 3, '#0A0A1A'), T(2, 0, 'ROBO 2', '#FFE04A', tiny=True)])
    jewel = dvd.part('jewel', (0, 8.5, 0), rot=(0, -24, 0))
    jewel.box((-9, 8.5, -8), (9, 10.5, 8), '#C8D0D8', name='jewel_case',
              top=[R(1, 0, 17, 16, '#2A1A4A'), GAME(2, 1, 15, 11, 'maze', ('#1A1028', '#6A4A2A', '#3A2A50', '#F0B030',
                                                                           '#FFE04A', '#FFFFFF')),
                   T(2, 12, 'GEM', '#F0B030'), V(0, 0, 16, '#8A9098')],
              front=[H(0, 0, 18, '#E8ECF0')], right=[H(0, 0, 16, '#E8ECF0')])
    top = jewel.part('top_box', (0, 10.5, 0), rot=(0, 40, 0))
    top.box((-6, 10.5, -7.5), (6, 14.5, 7.5), '#E8E4D8', name='little_box',
            top=[R(1, 1, 10, 13, '#D83A3A'), GAME(2, 2, 8, 7, 'road', ('#1A1A1A', '#FF8A30', '#7A3A8A', '#3A8A3A',
                                                                       '#2A2A2A', '#FFFFFF')),
                 T(2, 10, 'GO!', '#FFFFFF')],
            front=[R(0, 0, 12, 4, '#D83A3A'), T('c', 0, 'RACE', '#FFFFFF', tiny=True)],
            right=[R(0, 0, 15, 4, '#D83A3A')])
    # leaning on its left bottom edge against the cartridge box's top corner
    lean = pile.part('lean', (18.5, 0, 0))
    lean.box((18.5, 0, -10), (21, 27, 10), '#1A1A22', rot=(0, 0, 22), origin=(18.5, 0, 0), name='leaning_case',
             right=[R(1, 1, 18, 25, '#0A0A14'), GAME(2, 2, 16, 18, 'blocks', ('#0A0A14', '#5A5A6A', '#FF5A5A',
                                                                             '#5AE05A', '#5A8AFF', '#FFE04A')),
                    T(3, 21, 'DROP', '#FFE04A')],
             front=[R(0, 0, 3, 27, '#2A6AD8'), V(1, 2, 20, '#FFFFFF')])
    carts = []
    for k, (x, z, turn, colour) in enumerate(((-9, 17, 18, '#8A8C94'), (6, 16, -12, '#C83A3A'))):
        cart = pile.part(f'cart{k}', (x, 0, z), rot=(0, turn, 0))
        cart.box((x - 5, 0, z - 4), (x + 5, 2.5, z + 4), colour, name=f'cart{k}_shell',
                 top=[R(2, 1, 6, 5, '#E8E4D8'), R(3, 2, 4, 2, '#3A7AD0' if k else '#3CB043'), H(3, 5, 4, '#1A1A22')],
                 front=[VENTS(1, 1, 8, 1, 'base-1', period=2, vertical=True)])
        carts.append(cart)

    c = m.clip('focused', 4.6)
    c.hop(top, 0.15, dur=1.25, height=15, squash=0.25, spin=(360, 0, 0))
    # drifting a little away from the leaning box while in the air, so its corners clear it as it turns end over end
    c.curve(top, 'position', 0.375, 0.625, lambda u: (-1.2 * math.sin(math.pi * u), 0, 0))
    c.squash(jewel, 1.38, 0.18, 0.35)
    c.squash(pile, 1.4, 0.06, 0.4)
    c.swing(lean, 1.95, 1.3, (0, 0, -20), hold=0.25, ease_out='out', ease_back='bounce')
    for k, cart in enumerate(carts):
        c.hop(cart, 2.2 + 0.15 * k, dur=0.45, height=2, squash=0.12)
    c.squash(pile, 3.25, 0.05, 0.35)
    c.wiggle(top, 3.5, 0.8, amp=(0, 10, 0), cycles=2)
    return m
