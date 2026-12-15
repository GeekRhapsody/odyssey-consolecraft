"""Personal computers: IBM's PC and the PCs after it (DOS, Windows 3.x, Windows 9x, a gaming PC of the 2020s for
Windows, a laptop for Desktop Apps, a 2000s monitor for Flash), and the 8-bit personal computers of Japan (NEC's PC-88,
Sharp's X1, Fujitsu's FM-7) and France (Thomson's MO5 and TO8D). The shared pieces are computers_16bit.py's."""
import math

from craft import DESK, C, DIAG, DOTS, F, GRAD, H, KEYS, LED, P, PICTURE, R, S, T, V, VENTS, Model, parts
from systems import card
from systems.computers_16bit import (click, figure, floppy525, glass_size, glide, key_rows, monitor, mouse, picture,
                                     pointer, wave, zoom)

PLANE = ['...#..', '#..##.', '######', '...#..']
CAR = ['.##.', '####', '#..#']


# -- pictures ----------------------------------------------------------------------------------------------------------
def phosphor(x, y, w, h, lines=('A>DIR', 'ROCKET', 'A>'), fg='#46F071'):
    """A green screen: DOS's prompt and a listing, the cursor after the last line."""
    ops = [R(x, y, w, h, '#06120A')]
    for k, line in enumerate(lines):
        ops.append(T(x + 1, y + 1 + 6 * k, line, fg))
    k = len(lines) - 1
    ops.append(R(x + 1 + 4 * len(lines[-1]), y + 1 + 6 * k, 3, 5, fg))
    return ops


def green_game(x, y, w, h):
    """A made-up game on a green screen: ledges, a ladder and a coin."""
    g, d = '#46F071', '#1E6A34'
    return [R(x, y, w, h, '#06120A'), H(x, y + h - 2, w, g), H(x + 2, y + h - 8, 9, g), H(x + w - 10, y + h - 13, 8, g),
            V(x + w - 4, y + h - 12, 10, d), V(x + w - 2, y + h - 12, 10, d), T(x + 1, y + 1, 'ROCKET', d),
            C(x + w - 6, y + h - 16, 1, g)]


def commander(x, y, w, h):
    """A two-panel file manager in text mode: blue panels in cyan frames, a highlighted file, the command line and the
    function keys' bar."""
    blue, cyan, white, black = '#0000AA', '#55FFFF', '#FFFFFF', '#000000'
    half = w // 2
    ops = [R(x, y, w, h, blue)]
    for k, px in enumerate((x, x + half)):
        pw = half if k == 0 else w - half
        ops += [F(px, y, pw, h - 2, cyan), H(px + 1, y + 2, pw - 2, cyan)]
        ops += [H(px + 2, y + 4 + 2 * j, pw - 5 - (j * 3) % 4, white if j % 3 else cyan) for j in range((h - 7) // 2)]
    ops += [R(x + 1, y + 6, half - 2, 1, cyan), H(x + 2, y + 6, 4, black)]
    ops += [R(x, y + h - 2, w, 1, black), H(x + 1, y + h - 2, 3, '#AAAAAA'), R(x, y + h - 1, w, 1, '#00AAAA')]
    ops += [P(x + 1 + 4 * k, y + h - 1, black) for k in range(w // 4)]
    return ops


def dusk_city(x, y, w, h):
    """A made-up VGA game: a sky at dusk in bands of 256 colours over a city's skyline, its title."""
    bands = ['#1A0A3A', '#2E1050', '#4A1A6A', '#7A2A7A', '#B03A7A', '#E05A6A', '#F88A5A', '#FFB860']
    ops = [R(x, y + j * h // len(bands), w, h // len(bands) + 1, c) for j, c in enumerate(bands)]
    tops = [5, 8, 4, 9, 6, 3, 7, 5, 9, 4, 6, 8, 5, 7]
    for i in range(0, w, 2):
        th = tops[(i // 2) % len(tops)]
        ops.append(R(x + i, y + h - th, 2, th, '#120818'))
        if th > 5:
            ops.append(P(x + i, y + h - th + 2, '#FFD060'))
    return ops + [T(x + 1, y + 1, 'AERO', '#FFF4D0')]


def progman(x, y, w, h):
    """A made-up desktop of 1993: Program Manager's like, its navy title bar, the Main group open, the other groups
    minimised along the bottom."""
    navy, white, grey, ink = '#000080', '#FFFFFF', '#C0C0C0', '#000000'
    ops = [R(x, y, w, h, '#2A8A8A'), R(x + 1, y + 1, w - 2, h - 2, white), F(x + 1, y + 1, w - 2, h - 2, ink),
           R(x + 2, y + 2, w - 4, 2, navy), R(x + 2, y + 2, 2, 2, grey), R(x + w - 5, y + 2, 3, 2, grey),
           H(x + 3, y + 4, 2, ink), H(x + 7, y + 4, 3, ink)]
    gx, gy, gw, gh = x + 3, y + 6, w - 8, 7
    ops += [F(gx, gy, gw, gh, ink), R(gx + 1, gy + 1, gw - 2, 1, '#4060C0')]
    ops += [R(gx + 2 + 5 * k, gy + 3, 3, 2, c) for k, c in enumerate(('#E0C040', '#40A040', '#C04040', '#4080E0'))]
    ops += [R(x + 3 + 6 * k, y + h - 4, 4, 2, grey) for k in range(4)]
    ops += [P(x + 4 + 6 * k, y + h - 4, c) for k, c in enumerate(('#C04040', '#40A040', '#4080E0', '#E0C040'))]
    return ops


def games_group(x, y, w, h):
    """The Games group's window, opened: three made-up games' icons."""
    navy, ink = '#000080', '#000000'
    return [R(x, y, w, h, '#FFFFFF'), F(x, y, w, h, ink), R(x + 1, y + 1, w - 2, 2, navy),
            R(x + 2, y + 5, 3, 3, '#E04040'), R(x + 7, y + 5, 3, 3, '#40B0E0'), R(x + 12, y + 5, 3, 3, '#F0C030'),
            H(x + 2, y + 9, 3, ink), H(x + 7, y + 9, 3, ink), H(x + 12, y + 9, 3, ink)]


def brick_game(x, y, w, h):
    """A made-up brick breaker in its window: its title bar, rows of bricks over the dark."""
    ops = [R(x, y, w, h, '#101020'), F(x, y, w, h, '#000000'), R(x + 1, y + 1, w - 2, 2, '#000080'),
           R(x + 1, y + 1, 2, 2, '#C0C0C0')]
    for j, c in enumerate(('#E04040', '#F09030', '#F0D040', '#40B040')):
        ops += [R(x + 2 + 4 * i, y + 4 + j, 3, 1, c) for i in range((w - 3) // 4)]
    return ops


def win9x(x, y, w, h):
    """A made-up desktop of 1998: teal, icons down its left, the taskbar with its start button and clock."""
    teal, grey, white = '#008080', '#C0C0C0', '#FFFFFF'
    ops = [R(x, y, w, h, teal)]
    for k, (a, b) in enumerate((('#D0D0D0', '#3060C0'), ('#F0D060', '#C09030'), ('#E0E0E0', '#808080'))):
        ops += [R(x + 1, y + 1 + 5 * k, 3, 3, a), H(x + 1, y + 3 + 5 * k, 3, b), H(x + 1, y + 5 + 5 * k, 3, white)]
    ops += [R(x, y + h - 2, w, 2, grey), H(x, y + h - 2, w, white), R(x + 1, y + h - 1, 4, 1, '#808080'),
            P(x + 1, y + h - 1, '#40A040'), R(x + w - 5, y + h - 1, 4, 1, '#808080')]
    return ops


def autoplay(x, y, w, h):
    """A made-up game's AutoPlay window: its title bar, its splash and the Play button."""
    return [R(x, y, w, h, '#C0C0C0'), F(x, y, w, h, '#000000'), R(x + 1, y + 1, w - 2, 2, '#000080'),
            R(x + 2, y + 4, w - 4, 5, '#E05A20'), T(x + 3, y + 4, 'APEX', '#FFF0A0'), R(x + 2, y + 10, 9, 3, '#E8E8E8'),
            F(x + 2, y + 10, 9, 3, '#404040'), H(x + 4, y + 11, 5, '#000000'), R(x + 13, y + 10, 6, 3, '#E8E8E8'),
            F(x + 13, y + 10, 6, 3, '#404040')]


def race(x, y, w, h):
    """A made-up racing game: the coast's sky, the road running into the distance between the verges."""
    ops = [R(x, y, w, h // 2, '#70B8F0'), R(x, y + h // 2 - 2, w, 2, '#3A70B0'), R(x, y + h // 2, w, h - h // 2, '#3A9A3A')]
    for j in range(h - h // 2):
        half = 2 + j
        ops.append(H(x + w // 2 - half, y + h // 2 + j, 2 * half, '#5A5A62'))
        if j % 2 == 0:
            ops += [P(x + w // 2 - half, y + h // 2 + j, '#F0F0F0'), P(x + w // 2 + half - 1, y + h // 2 + j, '#E04040')]
    return ops


# -- IBM and its clones ------------------------------------------------------------------------------------------------
@card('pc')
def ibm_pc(mid):
    m = Model(mid, 'IBM PC', DESK, note='the IBM PC 5150 with its two full-height drives, its 5151 display showing '
              'DOS on green phosphor, its 83-key keyboard with the function keys at its left; its focused clip turns '
              'drive A\'s latch open, sends a 5.25-inch floppy somersaulting out and back in, types a wave across the '
              'keys and runs a made-up game in green')
    pearl, cover, black = '#E2DED3', '#D3CFC4', '#1E1E22'
    desk = m.part('desk', (0, 0, 0))
    unit = desk.part('unit', (0, 0, 13))
    front = [T(2, 2, 'IBM', '#2A3A7A'), VENTS(2, 8, 13, 5, 'base-1', period=1, vertical=True)]
    for x in (16, 31):
        front += [R(x, 1, 15, 12, black), H(x + 1, 6, 13, '#0A0A0C'), LED(x + 1, 2, '#4A1A16')]
    unit.box((-24, 0, -17), (24, 13.5, 11), cover, name='cover', top=[VENTS(4, 3, 40, 20, 'base-0.6', period=4)],
             right=[R(22, 5, 2, 3, '#D33A3A')])
    unit.box((-24, 0, 11), (24, 13.5, 13), pearl, name='bezel', front=front)
    unit.box((9, 8, 13), (14, 9, 13.5), '#C8C8C4', rim=False, name='latch_b')
    latch = parts.button(unit, 'latch_a', (-6, 8, 13), (-1, 9, 13.5), '#C8C8C4', pivot=(-1, 8.5, 13.25))
    busy = parts.light(unit, 'busy', (-7, 11.5, 13), (-6, 12.5, 13), '#FF3A2C')
    disk = floppy525(unit, 'disk', -1, 6.6, 6, size=11)
    mon = monitor(unit, 'monitor', -2, 13.5, 7, 36, 28, 22, '#CFCCC4', phosphor, bezel='#2A2A2C', glass=(3, 3, 25, 19),
                  extra=[R(30, 3, 4, 19, '#B2B1AF'), C(32, 8, 1.2, '#141416'), C(32, 13, 1.2, '#141416'),
                         T(3, 23, 'IBM', '#2A3A7A')])
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    game = picture(mon, 'game', mon.screen, green_game(0, 0, gw, gh))
    hero = figure(mon, 'hero', 'hero', {'#': '#46F071'}, x0 + 3, y0 + 7, mon.screen)
    kb = desk.part('keyboard', (0, 0, 22))
    kb.box((-24, 0, 15), (24, 2.2, 29), '#D8D4C8', name='keyboard_case',
           top=[R(2, 2, 5, 10, '#2A2A2C'), KEYS(2, 2, 5, 10, '#A8A59B', '#2A2A2C', stagger=False),
                R(36, 2, 10, 10, '#2A2A2C'), KEYS(37, 2, 9, 10, '#A8A59B', '#2A2A2C', stagger=False)],
           front=[H(0, 0, 48, 'base-0.6')])
    rows = key_rows(kb, 'keys', -15, 11, 2.2, 26.5, 5, '#E8E4DA', '#2A2A2C', pitch=2.0, h=0.5, step=0.2)

    c = m.clip('focused', 5.4)
    c.swing(latch, 0.1, 1.6, (0, 0, -90), hold=1.1)
    c.slide(disk, 0.3, 1.25, (0, 0, 12), hold=0.65, ease_out='out_back')
    c.pop(disk, 0.6, 0.65, (0, 7, 1), spin=(-360, 0, 0))
    c.squash(unit, 1.72, 0.07, 0.35)
    c.show(busy, [(1.8, 1.95), (2.05, 2.25), (2.35, 2.5), (2.6, 2.9)], busy.out)
    wave(c, rows, 1.85, gap=0.07, back=True)
    c.show(game, [(2.4, 4.6)], game.out)
    c.tween(hero, 'position', 2.42, 0.02, hero.out)
    c.path(hero, 2.6, 1.6, [(4, 0, 0), (7, 6, 0), (10, 6, 0), (13, 6, 0), (9, 0, 0)])
    for t in (2.75, 3.35, 3.95):
        c.hop(hero, t, dur=0.38, height=3, squash=0.0)
    c.tween(hero, 'position', 4.58, 0.02, tuple(-v for v in hero.out))
    wave(c, rows, 4.0, gap=0.06)
    c.hop(kb, 4.55, dur=0.4, height=1.2, squash=0.1)
    # rocked no further than the system unit it stands on can take
    c.wiggle(mon, 4.6, 0.6, amp=(0, 0, 2.8), cycles=2)
    return m


def desktop_pc(desk, name, w, h, d, colour, front):
    """A desktop case of the early 1990s lying on the desk, its front facing +z: returns its part."""
    part = desk.part(name, (0, 0, d / 2))
    part.box((-w / 2, 0, -d / 2), (w / 2, h, d / 2), colour, name=f'{name}_case', front=front,
             top=[VENTS(4, d - 6, w - 8, 3, 'base-0.6', period=1)], right=[VENTS(d - 8, 3, 6, h - 6, 'base-0.8')])
    return part


@card('dos')
def dos(mid):
    m = Model(mid, 'DOS', DESK, note='a 386 desktop of about 1991 with its VGA monitor on it showing a two-panel file '
              'manager in text mode, and its keyboard; its focused clip ejects a floppy from drive A in a double flip '
              'and takes it back, types in a wave, flickers the drive light and flies a plane over a made-up game\'s '
              'city at dusk')
    case, bezel, slot = '#CDC09F', '#D7CBAC', '#0C0C0E'
    desk = m.part('desk', (0, 0, 0))
    front = [T(2, 2, '386', '#5A5040'), R(2, 8, 9, 5, '#101010'), T(3, 8, '33', '#FF4A2E'), LED(12, 8, '#62FF7A'),
             LED(12, 10, '#E0A030'), R(15, 8, 2, 2, 'base-0.8'), R(15, 11, 2, 2, 'base-0.8'), C(20.5, 10.5, 1.3, '#BEBEBE'),
             VENTS(10, 2, 13, 4, 'base-1', period=2, vertical=True),
             R(26, 2, 18, 5, bezel), F(26, 2, 18, 5, 'base-0.6'), H(29, 4, 10, slot), LED(27, 5, '#2A3A2A'),
             R(26, 8, 18, 5, bezel), F(26, 8, 18, 5, 'base-0.6'), H(28, 10, 14, slot), R(34, 9, 2, 3, '#3A3A3C'),
             R(40, 13, 3, 1, '#D03A2A')]
    pc = desktop_pc(desk, 'case', 46, 15, 28, case, front)
    eject = parts.button(pc, 'eject', (16.5, 9.2, 14), (18.5, 9.8, 14.5), '#B8AE92')
    busy = parts.light(pc, 'busy', (4, 9.2, 14), (5, 10.2, 14), '#62FF7A')
    disk = parts.floppy(pc, 'disk', 11, 10.2, 9.5, size=8, colour='#2A2D33', shutter='#B9BCC2', pivot=(11, 10.5, 9.5))
    pc.box((-8, 15, -8), (8, 17, 4), '#C8BC9E', name='foot')
    mon = monitor(pc, 'monitor', 0, 17, 8, 34, 27, 22, '#D5C9AB', commander, inset=3, chin=2, bezel='#2A2622',
                  extra=[LED(29, 25, '#62FF7A')])
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    game = picture(mon, 'game', mon.screen, dusk_city(0, 0, gw, gh))
    plane = figure(mon, 'plane', PLANE, {'#': '#F0F0F8'}, x0 + 2, y0 + 12, mon.screen)
    kb = desk.part('keyboard', (0, 0, 22))
    kb.box((-23, 0, 16), (23, 2.2, 29), '#CEC2A4', name='keyboard_case',
           top=[R(2, 1, 30, 1, '#BCB29A'), KEYS(34, 3, 3, 8, '#BCB29A', '#8A8070', stagger=False),
                KEYS(38, 3, 6, 9, '#E5DDC8', '#8A8070', stagger=False), LED(39, 1, '#62FF7A')],
           front=[H(0, 0, 46, 'base-0.6')])
    rows = key_rows(kb, 'keys', -21, 9, 2.2, 27, 5, '#E5DDC8', '#8A8070', pitch=2.0, h=0.5, step=0.2)

    c = m.clip('focused', 5.4)
    c.press(eject, 0.05, depth=0.35, dur=0.18, axis=(0, 0, -1))
    c.slide(disk, 0.15, 1.45, (0, 0, 10), hold=0.85, ease_out='out_back')
    c.pop(disk, 0.45, 0.8, (0, 8, 1), spin=(0, 0, 720))
    c.squash(pc, 1.62, 0.07, 0.35)
    wave(c, rows, 1.7, gap=0.06)
    wave(c, rows, 2.0, gap=0.06, back=True)
    c.show(busy, [(1.75, 1.9), (2.0, 2.2), (2.3, 2.45), (2.55, 2.8)], busy.out)
    c.show(game, [(2.5, 4.55)], game.out)
    c.tween(plane, 'position', 2.52, 0.02, plane.out)
    c.path(plane, 2.6, 1.85, [(5, 2, 0), (10, -3, 0), (16, 1, 0), (21, -2, 0), (12, 2, 0)])
    c.tween(plane, 'position', 4.53, 0.02, tuple(-v for v in plane.out))
    for t in (2.9, 3.3, 3.7):
        c.press(rows[0], t, depth=0.4, dur=0.15)
    c.press(rows[4], 4.4, depth=0.4, dur=0.16)
    c.hop(mon, 4.6, dur=0.5, height=2, squash=0.12)
    return m


@card('windows3x')
def windows3x(mid):
    m = Model(mid, 'Windows 3.x', DESK, note='a 486 desktop of about 1993 with its SVGA monitor on it showing a '
              'made-up desktop of program groups, its keyboard and its mouse on a blue pad; its focused clip glides '
              'the mouse to open the Games group and a brick breaker, steers its paddle with the mouse while the ball '
              'flies, and closes it again')
    case, bezel, slot = '#D1C8B0', '#DAD2BC', '#0C0C0E'
    desk = m.part('desk', (0, 0, 0))
    front = [T(2, 2, '486', '#5A5040'), R(2, 8, 9, 5, '#101010'), T(3, 8, '66', '#FF4A2E'), LED(12, 8, '#62FF7A'),
             LED(12, 10, '#FF4A2E'), R(15, 8, 2, 2, 'base-0.8'), R(15, 11, 2, 2, 'base-0.8'),
             VENTS(10, 2, 11, 4, 'base-1', period=2, vertical=True),
             R(23, 1, 19, 4, '#2A2A2E'), H(25, 3, 12, '#4A4A50'), LED(39, 2, '#E0A030'),
             R(23, 6, 19, 4, bezel), F(23, 6, 19, 4, 'base-0.6'), H(25, 8, 15, slot),
             R(23, 11, 19, 3, bezel), F(23, 11, 19, 3, 'base-0.6'), H(28, 12, 9, slot), R(38, 12, 2, 1, 'base-1')]
    pc = desktop_pc(desk, 'case', 44, 15, 27, case, front)
    pc.box((-8, 15, -8), (8, 17, 4), '#CBC2AA', name='foot')
    mon = monitor(pc, 'monitor', 0, 17, 8, 34, 27, 22, '#D8D0BA', progman, inset=3, chin=2, bezel='#2A2622',
                  extra=[LED(29, 25, '#62FF7A')])
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    group = picture(mon, 'group', mon.screen, games_group(0, 0, 17, 11), rect=(x0 + 5, y1 - 14, x0 + 22, y1 - 3),
                    lift=0.1)
    game = picture(mon, 'game', mon.screen, brick_game(0, 0, gw - 2, gh - 2), rect=(x0 + 1, y0 + 1, x1 - 1, y1 - 1),
                   lift=0.2)
    paddle = figure(mon, 'paddle', ['#####'], {'#': '#E8E8F0'}, x0 + 11, y0 + 3, mon.screen)
    ball = figure(mon, 'ball', ['#'], {'#': '#FFFFFF'}, x0 + 13, y0 + 5, mon.screen)
    ptr = pointer(mon, 'pointer', mon.screen, 20, 8)
    desk.box((-23, 0, 16), (17, 2.2, 28), '#D2CAB4', name='keyboard_case',
           top=[R(2, 1, 24, 1, '#BFB8A6'), KEYS(2, 3, 24, 8, '#E6E0D0', '#8A8070'), KEYS(28, 3, 3, 8, '#BFB8A6',
                                                                                       '#8A8070', stagger=False),
                KEYS(32, 3, 6, 8, '#E6E0D0', '#8A8070', stagger=False)],
           front=[H(0, 0, 40, 'base-0.6')])
    desk.box((19, 0, 15), (31, 0.4, 27), '#27406E', name='pad', rim=False, top=[F(0, 0, 12, 12, 'base-0.6')])
    rat = mouse(desk, 'mouse', 25, 0.4, 21, '#DCD5C2', w=4.5, d=7, h=1.6, buttons=2)

    c = m.clip('focused', 5.6)
    c.hop(rat, 0.05, dur=0.35, height=1.2, squash=0.15)
    glide(c, ptr, rat, [(0.35, 0.4, (-10, -8)), (1.35, 0.35, (-12, -1)), (4.3, 0.35, (-17, 4)), (5.0, 0.4, (0, 0))],
          gain=3.2)
    click(c, rat, 0.85, double=True)
    c.show(group, [(1.1, 4.75)], group.out)
    click(c, rat, 1.75, double=True)
    c.show(game, [(2.0, 4.75)], game.out)
    c.hide(ptr, [(2.35, 4.3)])
    for f in (paddle, ball):
        c.tween(f, 'position', 2.02, 0.02, f.out)
        c.tween(f, 'position', 4.73, 0.02, tuple(-v for v in f.out))
    c.tween(paddle, 'position', 2.45, 0.35, (-6, 0, 0))
    c.tween(paddle, 'position', 3.05, 0.4, (11, 0, 0))
    c.tween(paddle, 'position', 3.75, 0.35, (-5, 0, 0))
    c.tween(rat, 'position', 2.45, 0.35, (-6 / 3.2, 0, 0))
    c.tween(rat, 'position', 3.05, 0.4, (11 / 3.2, 0, 0))
    c.tween(rat, 'position', 3.75, 0.35, (-5 / 3.2, 0, 0))
    c.path(ball, 2.4, 1.8, [(-5, 6, 0), (-6, 1, 0), (1, 8, 0), (5, 1, 0), (2, 9, 0), (0, 1, 0)])
    click(c, rat, 4.65)
    c.squash(pc, 4.85, 0.06, 0.35)
    c.wiggle(mon, 4.9, 0.6, amp=(0, 0, 3), cycles=2)
    return m


@card('windows9x')
def windows9x(mid):
    m = Model(mid, 'Windows 9x', DESK, note='a beige mini tower of about 1998, its monitor beside it showing a '
              'made-up teal desktop with its taskbar, its keyboard and mouse; its focused clip slides the CD-ROM\'s '
              'tray out, spins a CD down onto it and takes it in, clicks Play on the made-up game\'s window and races '
              'its car down the road')
    case, bezel = '#D8D2C2', '#E0DACB'
    desk = m.part('desk', (0, 0, 0))
    tower = desk.part('tower', (-20.5, 0, 12))
    front = [R(1, 3, 13, 3, bezel), F(1, 3, 13, 3, 'base-0.7'), R(11, 4, 2, 1, 'base-1'), R(1, 7, 13, 2, bezel),
             F(1, 7, 13, 2, 'base-0.7'), R(3, 11, 9, 2, bezel), H(4, 11, 6, '#101012'), R(4, 15, 7, 2, '#8A8478'),
             C(7.5, 22.5, 1.8, '#C8C2B2'), C(7.5, 22.5, 1.0, '#A8A292'), R(4, 26, 2, 1, 'base-1'),
             VENTS(2, 28, 11, 4, 'base-1', period=1)]
    tower.box((-28, 0, -14), (-13, 34, 12), case, name='tower_case', front=front,
              right=[VENTS(4, 4, 18, 26, 'base-0.8', period=3, vertical=True)])
    busy = parts.light(tower, 'busy', (-17, 26, 12), (-16, 27, 12), '#62FF7A')
    eject = parts.button(tower, 'eject', (-17, 29, 12), (-15, 29.6, 12.5), '#C9C3B4')
    tray = tower.part('tray', (-20.5, 28.6, 6))
    tray.box((-26.5, 28.2, 1), (-14.5, 28.9, 11.95), '#2C2C30', name='tray_bed', top=[C(6, 5.5, 4.4, '#202024')],
             front=[R(0, 0, 12, 1, bezel)])
    cd = parts.disc(tray, 'cd', -20.5, 28.9, 6.5, r=4.3, colour='#C8CACF', label=('#2A7AE0', '#F0D040'))
    desk.box((-1, 0, -8), (11, 2, 2), '#D2CCBC', name='foot')
    mon = monitor(desk, 'monitor', 5, 2, 4, 30, 27, 22, '#DDD7C8', win9x, inset=3, chin=3, bezel='#2A2826',
                  extra=[LED(25, 24, '#62FF7A'), R(20, 24, 2, 1, 'base-1')])
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    window = picture(mon, 'autoplay', mon.screen, autoplay(0, 0, 21, 14), rect=(x0 + 2, y1 - 16, x0 + 23, y1 - 2),
                     lift=0.1)
    road = picture(mon, 'race', mon.screen, race(0, 0, gw, gh), lift=0.2)
    car = figure(mon, 'car', CAR, {'#': '#E83A3A'}, x0 + gw / 2 - 2, y0 + 4, mon.screen)
    ptr = pointer(mon, 'pointer', mon.screen, 18, 6)
    kb = desk.part('keyboard', (4, 0, 21))
    kb.box((-14, 0, 15), (22, 2.2, 27), '#DCD6C7', name='keyboard_case',
           top=[R(2, 1, 22, 1, '#C9C3B4'), KEYS(2, 3, 22, 8, '#ECE8DC', '#8A8478'), KEYS(26, 3, 8, 8, '#ECE8DC',
                                                                                       '#8A8478', stagger=False)],
           front=[H(0, 0, 36, 'base-0.6')])
    arrows = parts.button(kb, 'arrows', (13.5, 2.2, 23), (17.5, 2.7, 25), '#C9C3B4', top=[R(1, 0, 2, 1, 'base-0.8')])
    desk.box((24, 0, 15), (34, 0.4, 26), '#3A3A42', name='pad', rim=False)
    rat = mouse(desk, 'mouse', 29, 0.4, 20.5, '#E2DCCD', w=4.5, d=7, h=1.6, buttons=2)

    c = m.clip('focused', 5.6)
    c.press(eject, 0.05, depth=0.35, dur=0.18, axis=(0, 0, -1))
    c.slide(tray, 0.15, 1.6, (0, 0, 9.5), hold=1.0, ease_out='out_back')
    c.pop(cd, 0.5, 0.85, (0, 9, 0), spin=(0, 720, 0))
    c.squash(tower, 1.77, 0.06, 0.35)
    c.show(busy, [(1.85, 2.0), (2.1, 2.3), (2.4, 2.6)], busy.out)
    c.show(window, [(2.2, 3.05)], window.out)
    glide(c, ptr, rat, [(2.35, 0.4, (-14, 3)), (3.0, 0.3, (-14, -3)), (4.7, 0.4, (0, 0))], gain=3.2)
    click(c, rat, 2.85)
    c.show(road, [(3.05, 4.65)], road.out)
    c.hide(ptr, [(3.05, 4.65)])
    c.tween(car, 'position', 3.07, 0.02, car.out)
    c.curve(car, 'position', 3.2, 1.3, lambda u: (5 * math.sin(2 * math.pi * 1.5 * u) * math.sin(math.pi * u), 0, 0))
    c.curve(arrows, 'rotation', 3.2, 1.3, lambda u: (0, 0, -10 * math.sin(2 * math.pi * 1.5 * u) * math.sin(math.pi * u)))
    c.tween(car, 'position', 4.63, 0.02, tuple(-v for v in car.out))
    c.hop(tower, 4.75, dur=0.5, height=2, squash=0.12)
    c.wiggle(mon, 4.85, 0.6, amp=(0, 0, 3), cycles=2)
    return m


# -- Windows, Desktop Apps and Flash: no hardware of their own -----------------------------------------------------------
RAINBOW = ('#FF3A4A', '#FF8A2A', '#FFD83A', '#5AE05A', '#3AD0E0', '#4A7AFF', '#B05AF0')


def rainbow_keys(x, y, w, h, pitch=2):
    """A gaming keyboard's keys from above, each lit in its column's colour of the rainbow."""
    def paint(cv):
        X, Y = cv.X(x, w), cv.Y(y, h)
        cv.rect(X, Y, w, h, '#0C0C10')
        for r in range(0, h, pitch):
            for i in range((r // pitch) % 2, w, pitch):
                cv.put(X + i, Y + r, cv.col(RAINBOW[min(len(RAINBOW) - 1, i * len(RAINBOW) // w)]))
    return paint


def blooms(x, y, w, h):
    """A made-up desktop of the 2020s: a dark wallpaper of soft blooms, shortcuts at its top left, the taskbar floating
    at its foot with its icons in the middle."""
    ops = [R(x, y, w, h, '#16205A'), C(x + w * 0.3, y + h * 0.75, h * 0.55, '#2A44A8'),
           C(x + w * 0.7, y + h * 0.4, h * 0.5, '#5A34B0'), C(x + w * 0.64, y + h * 0.45, h * 0.28, '#9A5AE0'),
           C(x + w * 0.27, y + h * 0.75, h * 0.28, '#4A7AE8')]
    ops += [R(x + 1, y + 1 + 4 * k, 2, 2, c) for k, c in enumerate(('#FF7A3A', '#F0C040', '#50A0F0'))]
    ops += [H(x + 1, y + 3 + 4 * k, 2, '#C8D0F0') for k in range(3)]
    ops += [R(x + w // 2 - 7, y + h - 2, 14, 2, '#1A1E30')]
    ops += [P(x + w // 2 - 5 + 2 * k, y + h - 2, c) for k, c in enumerate(('#4A8AFF', '#F0C040', '#FF7A3A', '#5AE05A',
                                                                            '#C0C8E0'))]
    return ops


def ember(x, y, w, h):
    """A made-up game of the 2020s: a valley under a glowing sky, mountains in the haze, its title."""
    ops = [R(x, y + j * (h // 2) // 4, w, h // 2 // 4 + 1, c) for j, c in enumerate(('#1A4A7A', '#2A6A8A', '#E0905A',
                                                                                    '#F8C070'))]
    for i in range(w):
        peak = max(6 - abs(i - w // 4) * 0.7, 4.5 - abs(i - 3 * w // 4) * 0.6, 1)
        top = h // 2 + 2 - round(peak)
        ops.append(V(x + i, y + top, h // 2 + 2 - top, '#4A2A6A'))
    ops += [R(x, y + h // 2 + 2, w, h - h // 2 - 2, '#2A7A3A'), H(x, y + h // 2 + 2, w, '#6ABA4A'),
            R(x, y + h - 2, w, 2, '#5A3A20'), T(x + 2, y + 1, 'EMBER', '#FFF0D0')]
    return ops


@card('windows')
def windows(mid):
    m = Model(mid, 'Windows', DESK, note='a gaming PC of the 2020s: a black tower with three lit fans behind its '
              'front and its insides glowing through its side, a wide monitor showing a made-up desktop, a rainbow-lit '
              'keyboard and a mouse on a mat with a lit edge; its focused clip spins the fans up, chases the lights, '
              'double-clicks a made-up game and plays it on WASD and the mouse')
    black = '#141418'
    desk = m.part('desk', (0, 0, 0))
    desk.box((-30, 0, 3), (16, 0.3, 21), '#16161C', name='mat', rim=False,
             top=[F(0, 0, 46, 18, '#3AD0E0'), H(1, 17, 44, '#B05AF0')])
    stand = desk.part('stand', (-6, 0, -6))
    stand.box((-13, 0, -13), (1, 1.2, -3), '#2A2A30', name='base')
    stand.box((-7.5, 1.2, -10), (-4.5, 14, -7), '#2A2A30', name='column')
    mon = monitor(stand, 'monitor', -6, 7, -4, 40, 24, 3, black, blooms, inset=1, chin=1, front_d=3,
                  extra=[H(18, 23, 4, '#3A3A44')])
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    game = picture(mon, 'game', mon.screen, ember(0, 0, gw, gh))
    hero = figure(mon, 'hero', 'hero', {'#': '#FFE070'}, x0 + 8, y0 + 9, mon.screen)
    ptr = pointer(mon, 'pointer', mon.screen, 20, 9)
    tower = desk.part('tower', (25.5, 0, 12))
    front = [R(1, 1, 15, 33, '#1A1A22')]
    for k, ring in enumerate(('#3AD0E0', '#FF4AB0', '#8A5AFF')):
        front += [C(8.5, 6.5 + 10.5 * k, 4.6, ring), C(8.5, 6.5 + 10.5 * k, 3.6, '#101016')]
    side = [R(1, 1, 26, 33, '#18181E'), R(4, 3, 20, 24, '#22262E'), R(5, 18, 19, 3, '#3A3E48'), H(5, 18, 19, '#5AE05A'),
            C(10, 9, 3, '#2A2E38'), C(10, 9, 2, '#B05AF0'), R(1, 28, 26, 6, '#202028')]
    side += [V(16 + k, 4, 7, c) for k, c in enumerate(('#FF3A4A', '#FFD83A', '#3AD0E0', '#B05AF0'))]
    tower.box((17, 1, -16), (34, 36, 12), black, name='case', front=front, right=side,
              top=[DOTS(2, 2, 13, 24, '#2A2A32')])
    for fx, fz in ((18, 10), (33, 10), (18, -14), (33, -14)):
        tower.box((fx - 1, 0, fz - 1), (fx + 1, 1, fz + 1), '#2A2A30', rim=False, name='foot',
                  flat=('front', 'back', 'left', 'right', 'top', 'bottom'))
    fans = [parts.cross(tower, f'fan{k}', 25.5, 35 - 6.5 - 10.5 * k, 12, size=7, arm=1, h=0.35, colour='#3A3A44',
                        flat=False) for k in range(3)]
    lights = [parts.light(tower, f'glow{k}', (19 + 4 * k, 0.4, 12), (22 + 4 * k, 0.9, 12), c)
              for k, c in enumerate(('#3AD0E0', '#FF4AB0', '#8A5AFF', '#5AE05A'))]
    # the keyboard far enough left that the mouse's glide to the game's shortcut (below) stays clear of it
    kb = desk.part('keyboard', (-12, 0.3, 11))
    kb.box((-29, 0.3, 5), (5, 1.8, 16), '#101014', name='keyboard_case', top=[rainbow_keys(1, 1, 32, 9)])
    w_key = parts.button(kb, 'w', (-24, 1.8, 9), (-22.6, 2.4, 10.4), '#F0F0F8')
    asd = parts.button(kb, 'asd', (-26, 1.8, 11), (-20.4, 2.4, 12.4), '#F0F0F8')
    rat = mouse(desk, 'mouse', 12.5, 0.3, 13, '#1A1A20', w=4, d=7, h=1.8, buttons=2, seam='#3AD0E0')

    c = m.clip('focused', 5.6)
    for k, fan in enumerate(fans):
        c.turn(fan, 0.05 + 0.1 * k, 5.3 - 0.1 * k, (0, 0, -360 * (5 + k)))
    for rnd in range(3):
        for k, lamp in enumerate(lights):
            t = 0.1 + 1.7 * rnd + 0.18 * k
            c.show(lamp, [(t, t + 0.3)], lamp.out)
    glide(c, ptr, rat, [(0.35, 0.45, (-18, -7)), (4.4, 0.45, (0, 0))], gain=3.5)
    click(c, rat, 0.95, double=True)
    zoom(c, game, 1.3, 4.05)
    c.hide(ptr, [(1.3, 4.3)])
    c.tween(hero, 'position', 1.55, 0.02, hero.out)
    c.tween(hero, 'position', 4.05, 0.02, tuple(-v for v in hero.out))
    for t, dx in ((1.8, 5), (2.5, 5), (3.2, -6)):
        c.press(asd, t - 0.05, depth=0.4, dur=0.3)
        c.tween(hero, 'position', t, 0.35, (dx, 0, 0))
    c.tween(hero, 'position', 3.7, 0.3, (-4, 0, 0))
    for t in (2.15, 2.85):
        c.press(w_key, t - 0.05, depth=0.4, dur=0.18)
        c.hop(hero, t, dur=0.4, height=5, squash=0.0)
    click(c, rat, 3.5)
    c.hop(tower, 4.6, dur=0.5, height=1.5, squash=0.1)
    c.wiggle(stand, 4.7, 0.6, amp=(0, 0, 2.5), cycles=2)
    return m


def shortcuts(x, y, w, h):
    """A made-up desktop of shortcuts: a dawn sky over hills, a column of shortcuts down its left (each icon with its
    little arrow, the first a made-up game) and the taskbar."""
    ops = [GRAD(x, y, w, h - 2, '#7AAAF0', '#F8C0D0', steps=5), C(x + w * 0.7, y + h + 4, 10, '#4A9A5A'),
           C(x + w * 0.25, y + h + 6, 11, '#5AAA6A')]
    for k, (a, b) in enumerate((('#E84A3A', '#FFD040'), ('#3A7AE0', '#E8F0FF'), ('#4AB05A', '#E8F8E8'))):
        ix, iy = x + 2, y + 1 + 5 * k
        ops += [R(ix, iy, 3, 3, a), P(ix + 1, iy + 1, b), R(ix, iy + 2, 2, 1, '#FFFFFF'), P(ix + 1, iy + 2, '#2A6AE0'),
                H(ix, iy + 4, 3, '#FFFFFF')]
    ops += [R(x, y + h - 2, w, 2, '#1E222C'), P(x + 1, y + h - 2, '#4A8AFF')]
    ops += [P(x + 4 + 2 * k, y + h - 2, c) for k, c in enumerate(('#F0C040', '#E84A3A', '#C0C8E0'))]
    return ops


def window_game(x, y, w, h):
    """A made-up game in its window: its dark title bar and close button, a sky over ledges."""
    return [R(x, y, w, h, '#8AD0FF'), R(x, y, w, 2, '#2A2E3A'), R(x + w - 3, y, 3, 2, '#E04040'),
            R(x, y + h - 2, w, 2, '#4AA04A'), H(x + 3, y + h - 6, 5, '#7A5A3A'), H(x + w - 8, y + h - 8, 5, '#7A5A3A'),
            C(x + w - 4, y + 4, 1.4, '#FFF0A0'), F(x, y, w, h, '#1E222C')]


@card('desktop')
def desktop(mid):
    m = Model(mid, 'Desktop Apps', DESK, note='an unbranded laptop, open, its screen showing a made-up desktop of '
              'shortcuts; its focused clip nods the lid shut and springs it open, double-clicks the game\'s shortcut on '
              'the touchpad, zooms its window open, hops its figure and clicks it shut')
    body = '#6B6E74'
    desk = m.part('desk', (0, 0, 0))
    base = desk.part('base', (0, 0, 0))
    base.box((-22, 0, -14), (22, 2.4, 13), body, name='base_case',
             top=[R(5, 2, 34, 13, '#1A1B1F'), KEYS(6, 3, 32, 11, '#2E3036', '#1A1B1F'), DOTS(1, 3, 3, 11, 'base-1.5'),
                  DOTS(40, 3, 3, 11, 'base-1.5'), R(16, 17, 12, 7, 'base+0.6'), F(16, 17, 12, 7, 'base-0.4')],
             front=[H(18, 1, 8, 'base-1')])
    pad = parts.button(base, 'touchpad', (-5.8, 2.4, 3.2), (5.8, 2.65, 9.8), '#7E8188')
    lid = base.part('lid', (0, 2.4, -14), rot=(-14, 0, 0))
    lid.box((-22, 2.4, -14.8), (22, 30.4, -14), body, name='lid_case',
            front=[R(0, 0, 44, 28, '#121316'), P(22, 0, '#3A3A44'), PICTURE(1, 1, 42, 24, shortcuts)],
            back=[R(18, 11, 8, 5, 'base+0.5')])
    glass = (-21, 5.4, 21, 29.4, -14.0)
    win = picture(lid, 'window', glass, window_game(0, 0, 24, 15), rect=(-10, 10, 14, 25), pivot=(-17.5, 26.9))
    hero = figure(lid, 'hero', 'hero', {'#': '#E84A3A'}, -6, 17, glass)
    ptr = pointer(lid, 'pointer', glass, 28, 11)

    c = m.clip('focused', 5.4)
    c.swing(lid, 0.1, 0.95, (42, 0, 0), hold=0.1, ease_out='inout', ease_back='out_back')
    c.squash(base, 0.55, 0.08, 0.35)
    glide(c, ptr, None, [(1.1, 0.45, (-25, 9)), (3.75, 0.35, (5, 6)), (4.55, 0.45, (0, 0))])
    for t in (1.65, 1.81):
        c.press(pad, t, depth=0.2, dur=0.12)
    zoom(c, win, 1.95, 4.15)
    c.tween(hero, 'position', 2.2, 0.02, hero.out)
    for t in (2.4, 2.9, 3.4):
        c.hop(hero, t, dur=0.42, height=4, squash=0.0)
    c.path(hero, 2.4, 1.4, [(4, 0, 0), (8, 0, 0), (12, 0, 0)])
    c.tween(hero, 'position', 4.1, 0.02, tuple(-v for v in hero.out))
    c.press(pad, 4.1, depth=0.2, dur=0.12)
    c.hop(base, 4.6, dur=0.5, height=2, squash=0.12)
    return m


def browser(x, y, w, h):
    """A browser of the 2000s filling the screen: its title bar, toolbar and address bar with Go, the page with a Flash
    movie loading in it, the status bar."""
    return [GRAD(x, y, w, 2, '#0A246A', '#3A6EA5', steps=4, vertical=False), P(x + w - 2, y, '#E04030'),
            R(x, y + 2, w, 3, '#D4D0C8'), R(x + 5, y + 3, w - 10, 1, '#FFFFFF'), R(x + w - 4, y + 3, 3, 1, '#40A040'),
            R(x, y + 5, w, h - 7, '#FFFFFF'), R(x + 3, y + 6, w - 6, 12, '#141428'), T(x + 8, y + 7, 'LOAD', '#E8E8F0'),
            F(x + 6, y + 14, w - 12, 3, '#9A9AB0'), R(x, y + h - 2, w, 2, '#D4D0C8'), H(x + 1, y + h - 1, 4, '#808080')]


def flash_title(x, y, w, h):
    """A made-up Flash game's title and its PLAY button."""
    return [R(x, y, w, h, '#2A1A5A'), R(x, y + h - 3, w, 3, '#4A2A8A'), T(x + 3, y, 'HOP!', '#FFD040'),
            R(x + 3, y + 6, 17, 6, '#F0F0F0'), T(x + 4, y + 6, 'PLAY', '#2A1A5A')]


def flash_game(x, y, w, h):
    return [R(x, y, w, h, '#7AC8F8'), R(x, y + h - 3, w, 3, '#5AB04A'), H(x, y + h - 3, w, '#8AE07A'),
            C(x + 4, y + 3, 1.5, '#FFFFFF'), C(x + 6, y + 3, 1.8, '#FFFFFF'), R(x + w - 6, y + h - 5, 2, 2, '#C04030')]


def flash_menu(x, y, w, h):
    """The Flash Player's menu, as the right button brings it up, its last entry chosen."""
    return [R(x, y, w, h, '#F4F4F4'), F(x, y, w, h, '#808080'), H(x + 2, y + 2, w - 5, '#202020'),
            H(x + 2, y + 4, w - 4, '#202020'), H(x + 1, y + 6, w - 2, '#C8C8C8'), R(x + 1, y + 7, w - 2, 2, '#0A246A'),
            H(x + 2, y + 7, w - 6, '#F4F4F4')]


@card('flash')
def flash(mid):
    m = Model(mid, 'Adobe Flash', DESK, note='a silver LCD monitor of the 2000s on its foot, a browser filling its '
              'screen with a made-up Flash game loading in the page, and a mouse; its focused clip fills the '
              'preloader, clicks PLAY, clicks the runner into hops, right-clicks the menu and loads the page again')
    silver, black = '#B8BBC0', '#121214'
    desk = m.part('desk', (0, 0, 0))
    desk.box((-8, 0, -11), (8, 1.2, 1), silver, name='foot', top=[F(0, 0, 16, 12, 'base-0.6')])
    desk.box((-6, 1.2, -9), (6, 1.8, -1), silver, name='foot_top', rim=False)
    desk.box((-2, 1.8, -7), (2, 10, -4), '#A8ABB0', name='neck')
    panel = desk.part('panel', (0, 6, -4))
    mon = monitor(panel, 'monitor', 0, 6, 0, 34, 31, 4, silver, browser, inset=2, chin=5, bezel=black, front_d=2,
                  extra=[R(12, 27, 10, 3, 'base-0.4'), LED(27, 28, '#4AA8FF'), R(29, 28, 1, 1, 'base-1'),
                         R(31, 28, 1, 1, 'base-1')])
    panel.box((-13, 9, -4.1), (13, 34, -2), '#A8ABB0', name='panel_back', back=[VENTS(3, 3, 20, 5, 'base-1')])
    x0, y0, x1, y1, z = mon.screen
    gw, gh = glass_size(mon)
    bar = picture(mon, 'bar', mon.screen, [R(0, 0, gw - 14, 1, '#FF5A2A')],
                  rect=(x0 + 7, y1 - 16, x1 - 7, y1 - 15), pivot=(x0 + 7, y1 - 15.5))
    movie = (x0 + 3, y1 - 18, x1 - 3, y1 - 6)
    mw, mh = round(movie[2] - movie[0]), round(movie[3] - movie[1])
    title = picture(mon, 'title', mon.screen, flash_title(0, 0, mw, mh), rect=movie, lift=0.1)
    game = picture(mon, 'game', mon.screen, flash_game(0, 0, mw, mh), rect=movie, lift=0.1)
    menu = picture(mon, 'menu', mon.screen, flash_menu(0, 0, 11, 10), rect=(x0 + 14, y1 - 19, x0 + 25, y1 - 9),
                   lift=0.2)
    runner = figure(mon, 'runner', ['.#.', '###', '.#.', '#.#'], {'#': '#E83A3A'}, movie[0] + 4, movie[1] + 7,
                    mon.screen)
    ptr = pointer(mon, 'pointer', mon.screen, 22, 4)
    rat = mouse(desk, 'mouse', 21, 0, 8, '#C9CBCF', w=4.5, d=7, h=1.8, buttons=2)

    c = m.clip('focused', 5.6)
    c.tween(bar, 'position', 0.15, 0.02, bar.out)
    c.curve(bar, 'scale', 0.15, 0.95, lambda u: (-(1 - u) ** 1.3, 0, 0))
    c.tween(bar, 'position', 1.2, 0.02, tuple(-v for v in bar.out))
    c.show(title, [(1.2, 2.05)], title.out)
    glide(c, ptr, rat, [(1.25, 0.45, (-12, -8)), (3.75, 0.25, (-9, -6)), (4.85, 0.45, (0, 0))], gain=1.8)
    click(c, rat, 1.8)
    c.show(game, [(2.05, 4.5)], game.out)
    c.tween(runner, 'position', 2.07, 0.02, runner.out)
    for t in (2.4, 2.95, 3.5):
        click(c, rat, t - 0.06)
        c.hop(runner, t, dur=0.45, height=4, squash=0.0)
    c.path(runner, 2.4, 1.55, [(4, 0, 0), (8, 0, 0), (12, 0, 0)])
    c.tween(runner, 'position', 4.48, 0.02, tuple(-v for v in runner.out))
    click(c, rat, 3.95)
    c.show(menu, [(4.05, 4.5)], menu.out)
    click(c, rat, 4.35)
    c.wiggle(panel, 4.6, 0.8, amp=(4, 0, 0), cycles=2)
    return m


# -- Japan's and France's 8-bit computers ---------------------------------------------------------------------------------
EIGHT = {'k': '#000000', 'b': '#0000FF', 'r': '#FF0000', 'm': '#FF00FF', 'g': '#00FF00', 'c': '#00FFFF',
         'y': '#FFFF00', 'w': '#FFFFFF'}
KNIGHT = ['.ww.', 'wccw', '.cc.', 'c..c']


def n88_title(x, y, w, h):
    """A made-up role-playing game's title in the PC-88's eight colours: a castle against a magenta dusk, the
    title in yellow over its red shadow."""
    e = EIGHT
    ops = [R(x, y, w, h, e['b']), R(x, y + 11, w, 3, e['m'])]
    ops += [P(x + i, y + 10, e['m']) for i in range(0, w, 2)] + [P(x + i, y + 14, e['b']) for i in range(1, w, 2)]
    ops += [R(x + 9, y + 8, 10, 8, e['k']), R(x + 8, y + 6, 3, 10, e['k']), R(x + 17, y + 6, 3, 10, e['k']),
            R(x + 13, y + 5, 2, 4, e['k']), P(x + 13, y + 10, e['y']), P(x + 9, y + 8, e['y'])]
    ops += [R(x, y + h - 4, w, 4, e['g']), H(x, y + h - 4, w, e['c']), T(x + 6, y + 1, 'RUNE', e['r']),
            T(x + 5, y + 0, 'RUNE', e['y'])]
    return ops


def n88_basic(x, y, w, h):
    return [R(x, y, w, h, '#000000'), T(x + 1, y + 1, 'N88', '#FFFFFF'), T(x + 1, y + 7, 'BASIC', '#FFFFFF'),
            T(x + 1, y + 13, 'RUN', '#00FFFF'), R(x + 14, y + 13, 3, 5, '#FFFFFF')]


@card('pc88')
def pc88(mid):
    m = Model(mid, 'PC-88', DESK, note='an NEC PC-8801mkII SR with its two drives side by side, its display on it '
              'showing a made-up role-playing game in eight colours, and its keyboard; its focused clip flips DRIVE '
              '1\'s latch, pops the floppy out and back, runs N88-BASIC with the drive light flickering, ripples the '
              'keys and walks a knight across the title')
    case, bezel, ink = '#E8E3D0', '#EAD8AC', '#202020'
    desk = m.part('desk', (0, 0, 0))
    unit = desk.part('unit', (0, 0, 14))
    front = [R(1, 8, 43, 5, 'base-0.5'), T(3, 8, 'PC-8801', ink), R(37, 2, 6, 4, '#3A3A3A')]
    front += [LED(38 + 2 * (k % 2), 3 + 2 * (k // 2), c) for k, c in enumerate(('#3A2020', '#203A20', '#20203A',
                                                                                 '#3A3A20'))]
    for x in (2, 19):
        front += [R(x, 1, 16, 6, bezel), F(x, 1, 16, 6, 'base-0.8'), H(x + 2, 4, 12, '#2A2620'), LED(x + 1, 2, '#4A2020')]
    unit.box((-22.5, 0, -16), (22.5, 14, 14), case, name='case', front=front,
             top=[VENTS(4, 3, 37, 8, 'base-0.6', period=2)], right=[VENTS(3, 3, 22, 8, 'base-0.8', period=2)])
    unit.box((-12, 9.8, 14), (-7, 10.6, 14.5), '#5A5650', rim=False, name='latch2')
    latch = parts.button(unit, 'latch1', (5, 9.8, 14), (10, 10.6, 14.5), '#5A5650', pivot=(10, 10.2, 14.25))
    power = parts.button(unit, 'power', (11, 2.2, 14), (13, 4.2, 14.5), '#D8D0B8', front=[R(0, 0, 2, 2, 'base')])
    busy = parts.light(unit, 'busy', (-2.5, 11, 14), (-1.5, 12, 14), '#FF3A2C')
    disk = floppy525(unit, 'disk', 4.5, 9.2, 8, size=11)
    mon = monitor(unit, 'display', -1, 14, 9, 34, 27, 22, '#E2DCC8', n88_title, inset=3, chin=3, bezel='#3A3A3A',
                  extra=[T(3, 22, 'NEC', '#2A3A7A')])
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    basic = picture(mon, 'basic', mon.screen, n88_basic(0, 0, gw, gh))
    knight = figure(mon, 'knight', KNIGHT, {'w': '#FFFFFF', 'c': '#00FFFF'}, x0 + 2, y0 + 8, mon.screen)
    kb = desk.part('keyboard', (0, 0, 23))
    kb.box((-23, 0, 16), (23, 2.2, 30), case, name='keyboard_case',
           top=[R(2, 1, 32, 2, '#6C6D64'), KEYS(36, 4, 8, 9, '#CACBC4', '#6C6D64', stagger=False)],
           front=[H(0, 0, 46, 'base-0.6')])
    rows = key_rows(kb, 'keys', -21, 11, 2.2, 28, 5, '#CACBC4', '#6C6D64', pitch=2.0, h=0.5, step=0.15)

    c = m.clip('focused', 5.6)
    c.swing(latch, 0.1, 1.5, (0, 0, -90), hold=1.0)
    c.slide(disk, 0.3, 1.15, (0, 0, 11.5), hold=0.55, ease_out='out_back')
    c.pop(disk, 0.6, 0.55, (0, 5, 0), spin=(0, 0, 360))
    c.squash(unit, 1.6, 0.07, 0.35)
    c.press(power, 1.7, depth=0.4, dur=0.2, axis=(0, 0, -1))
    c.show(basic, [(1.8, 2.5)], basic.out)
    c.show(busy, [(1.8, 1.95), (2.05, 2.25), (2.35, 2.6)], busy.out)
    wave(c, rows, 2.6, gap=0.07)
    wave(c, rows, 2.95, gap=0.07, back=True)
    c.tween(knight, 'position', 2.55, 0.02, knight.out)
    c.path(knight, 2.7, 1.9, [(5, 0, 0), (10, 0, 0), (15, 0, 0), (20, 0, 0), (12, 0, 0)])
    for t in (2.85, 3.25, 3.65, 4.05):
        c.hop(knight, t, dur=0.3, height=1.5, squash=0.0)
    c.tween(knight, 'position', 4.62, 0.02, tuple(-v for v in knight.out))
    c.hop(kb, 4.55, dur=0.45, height=1.2, squash=0.1)
    c.wiggle(mon, 4.7, 0.6, amp=(0, 0, 3), cycles=2)
    return m


def colour_bars(x, y, w, h):
    """A television's colour bars, with its channel at the top left."""
    cols = ('#C0C0C0', '#C0C000', '#00C0C0', '#00C000', '#C000C0', '#C00000', '#0000C0')
    bw = w / len(cols)
    ops = [R(x + round(k * bw), y, round((k + 1) * bw) - round(k * bw), h - 5, c) for k, c in enumerate(cols)]
    ops += [R(x, y + h - 5, w, 5, '#101010'), R(x + 2, y + h - 4, 6, 3, '#F0F0F0'), R(x + 12, y + h - 4, 6, 3, '#404040'),
            T(x + 1, y + 1, '4', '#F0F0F0')]
    return ops


def hu_basic(x, y, w, h):
    return [R(x, y, w, h, '#000000'), T(x + 1, y + 1, 'X1', '#00FFFF'), T(x + 1, y + 7, 'BASIC', '#FFFFFF'),
            T(x + 1, y + 13, 'LOAD', '#FFFFFF'), R(x + 18, y + 13, 3, 5, '#FFFFFF')]


def railway(x, y, w, h):
    """A made-up railway game in eight colours: hills under a blue sky, the line running along the bottom on its
    sleepers, the title."""
    e = EIGHT
    ops = [R(x, y, w, h, e['c']), C(x + 6, y + h + 2, 9, e['g']), C(x + w - 5, y + h + 4, 10, e['g']),
           R(x, y + h - 4, w, 4, e['k']), H(x, y + h - 3, w, e['w'])]
    ops += [P(x + i, y + h - 2, e['y']) for i in range(0, w, 3)]
    return ops + [T(x + 2, y + 1, 'RAIL', e['b']), C(x + w - 4, y + 3, 1.5, e['y'])]


@card('x1')
def sharp_x1(mid):
    m = Model(mid, 'Sharp X1', DESK, note='Sharp\'s X1 in rose red, its cassette deck in its front, its black display '
              'on it showing the television\'s colour bars, and its keyboard; its focused clip switches the display '
              'to the computer, swings the deck\'s door open, flips a cassette out and back in, runs a made-up railway '
              'game\'s train along its line and goes back to the television')
    red, well = '#A33A44', '#2B2D2B'
    desk = m.part('desk', (0, 0, 0))
    unit = desk.part('unit', (0, 0, 14))
    unit.box((-21.5, 0, -14), (21.5, 12, 14), red, name='case',
             front=[T(2, 2, 'X1', '#F2F2EE'), H(2, 8, 7, '#D5D8E0'), R(13, 9, 17, 2, '#1A1A16'),
                    R(14, 9, 2, 1, '#5A5A60'), R(17, 9, 2, 1, '#5A5A60'), R(20, 9, 2, 1, '#5A5A60'),
                    R(36, 5, 3, 3, '#C83A3A'), F(35, 4, 5, 5, 'base-1')],
             top=[DIAG(2 + 3 * k, 7, 6, 'base-1') for k in range(13)])
    door = unit.part('door', (0, 3.5, 14))
    door.box((-8.5, 3.5, 14), (8.5, 11, 14.4), '#1E1A19', name='door_window',
             front=[R(1, 1, 15, 5, '#2E2826'), R(3, 2, 11, 3, '#4A4038'), R(5, 3, 2, 1, '#1A1614'),
                    R(10, 3, 2, 1, '#1A1614')])
    tape = parts.cassette(unit, 'tape', 0, 4, 11.5, w=11, h=7, label='#F0E8D0')
    mon = monitor(unit, 'display', 0, 12, 9, 38, 28, 22, '#1E1A19', colour_bars, inset=3, chin=5, bezel='#0A0808',
                  extra=[T(10, 21, 'SHARP', '#E8E8E8'), R(1, 26, 36, 1, '#D5D8E0')])
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    basic = picture(mon, 'basic', mon.screen, hu_basic(0, 0, gw, gh))
    game = picture(mon, 'game', mon.screen, railway(0, 0, gw, gh), lift=0.1)
    engine = figure(mon, 'engine', ['.y..', 'rrrr', 'rrrr', 'k..k'], {'y': '#FFFF00', 'r': '#FF0000', 'k': '#000000'},
                    x0 + 2, y0 + 7, mon.screen)
    kb = desk.part('keyboard', (0, 0, 23))
    kb.box((-21.5, 0, 16), (21.5, 2.2, 29), red, name='keyboard_case',
           top=[R(2, 1, 28, 2, '#3E4448'), R(2, 4, 30, 8, well), KEYS(35, 4, 6, 8, '#C9B85E', well, stagger=False)],
           front=[H(0, 0, 43, 'base-1')])
    tv_key = parts.button(kb, 'tv_key', (12, 2.2, 17), (16, 2.6, 18), '#C4C6B3')
    rows = key_rows(kb, 'keys', -19.5, 10.5, 2.2, 27, 4, '#3A3E3A', '#1E201E', pitch=2.0, h=0.5, step=0.1)

    c = m.clip('focused', 5.6)
    c.press(tv_key, 0.05, depth=0.35, dur=0.2)
    c.show(basic, [(0.2, 4.85)], basic.out)
    c.swing(door, 0.35, 1.9, (92, 0, 0), hold=1.25, ease_out='out')
    c.slide(tape, 0.6, 1.5, (0, 0, 5), hold=0.95, ease_out='out')
    c.pop(tape, 0.88, 0.85, (0, 9, 1), spin=(0, 360, 0))
    c.squash(unit, 2.25, 0.07, 0.35)
    wave(c, rows, 2.3, gap=0.08)
    c.show(game, [(2.6, 4.85)], game.out)
    c.tween(engine, 'position', 2.62, 0.02, engine.out)
    c.tween(engine, 'position', 2.75, 1.7, (24, 0, 0), ease='inout')
    c.shake(engine, 2.8, 1.6, amp=(0, 0.25, 0), cycles=9)
    c.tween(engine, 'position', 4.83, 0.02, (-24 - engine.out[0], 0, -engine.out[2]))
    c.press(tv_key, 4.75, depth=0.35, dur=0.2)
    c.hop(kb, 4.9, dur=0.4, height=1, squash=0.1)
    c.wiggle(mon, 4.95, 0.6, amp=(0, 0, 3), cycles=2)
    return m


def f_basic(x, y, w, h):
    return [R(x, y, w, h, '#000000'), T(x + 1, y + 1, 'FM-7', '#FFFFFF'), T(x + 1, y + 7, 'READY', '#00FFFF'),
            R(x + 1, y + 13, 3, 5, '#FFFFFF')]


def star_title(x, y, w, h):
    """A made-up FM-7 game's title: a star field in eight colours over a red planet, the title."""
    e = EIGHT
    ops = [R(x, y, w, h, e['k'])] + [P(x + (k * 11 + 5) % w, y + (k * 7 + 3) % (h - 6), e['w' if k % 2 else 'c'])
                                     for k in range(9)]
    ops += [C(x + w / 2, y + h + 6, 11, e['r']), C(x + w / 2 - 3, y + h + 4, 4, e['m']), T(x + 3, y + 3, 'COMET', e['y'])]
    return ops


@card('fm7')
def fm7(mid):
    m = Model(mid, 'FM-7', DESK, note='Fujitsu\'s FM-7, its keyboard in its case with the PF keys at the back, its '
              'colour display behind it and a data recorder at its side; its focused clip opens the recorder, twirls '
              'a cassette up out of it and back, holds PLAY while F-BASIC loads a made-up game, and plays it on the '
              'keypad')
    case, housing, dark = '#D8D6C2', '#DDD6AA', '#6E6656'
    desk = m.part('desk', (0, 0, 0))
    fm = desk.part('fm7', (0, 0, 14))
    fm.box((-22, 0, -14), (22, 10, -3), housing, name='housing',
           front=[T(2, 1, 'FM-7', '#3A3428'), R(36, 1, 6, 4, 'base-1.2'), R(37, 2, 2, 2, '#2A2A2A'),
                  LED(40, 2, '#FF3A2A')],
           top=[VENTS(2, 2, 40, 8, 'base-0.7', period=2)])
    keys = [R(2, 1, 19, 2, '#2E2A22')] + [R(2 + 4 * k, 1, 3, 1, dark) for k in range(5)] + \
           [R(2 + 4 * k, 2, 3, 1, dark) for k in range(5)] + [R(24, 1, 16, 2, '#2E2A22')] + \
           [R(25 + 3 * k, 1, 2, 2, dark) for k in range(5)] + \
           [R(1, 4, 33, 10, '#2E2A22'), KEYS(2, 4, 31, 9, '#ECE6D0', '#2E2A22'), R(2, 4, 2, 9, dark), R(31, 4, 2, 9, dark)]
    fm.box((-22, 0, -3), (22, 4.2, 14), case, name='deck', top=keys, front=[H(0, 1, 44, 'base-0.5')])
    pad = parts.button(fm, 'keypad', (13.5, 4.2, 1), (20.5, 4.8, 10), '#ECE6D0',
                       top=[KEYS(0, 0, 7, 9, '#ECE6D0', '#2E2A22', stagger=False)])
    mon = monitor(desk, 'display', -2, 0, -16, 32, 30, 22, '#CDCBBE', f_basic, inset=3, chin=9, bezel='#1E1C1A')
    gw, gh = glass_size(mon)
    x0, y0, x1, y1, z = mon.screen
    title = picture(mon, 'title', mon.screen, star_title(0, 0, gw, gh))
    ship = figure(mon, 'ship', 'ship', {'#': '#00FFFF'}, x0 + 10, y0 + 8, mon.screen)
    rec = desk.part('recorder', (30, 0, 4))
    rec.box((24, 0, -4), (36, 5, 12), '#3A3A3E', name='recorder_case',
            front=[R(1, 1, 10, 2, '#202024'), LED(10, 1, '#3A1A1A')], top=[R(1, 1, 10, 10, '#202024'), F(1, 1, 10, 10,
                                                                                                         '#4A4A50')])
    lid = rec.part('lid', (30, 5, -3))
    lid.box((25, 5, -3), (35, 5.6, 7), '#2A2A2E', name='lid_window', rim=False,
            top=[F(0, 0, 10, 10, '#4A4A52'), R(2, 3, 6, 4, '#4A4038')], flat=('front', 'back', 'left', 'right', 'bottom'))
    tape = rec.part('tape', (30, 4.2, 2))
    tape.box((26.5, 3.6, -1.5), (33.5, 4.3, 5.5), '#2A2A30', name='tape_shell', rim=False,
             top=[R(1, 1, 5, 4, '#E8DCC0'), H(1, 1, 5, '#D05030'), P(2, 3, '#3A3A40'), P(4, 3, '#3A3A40')],
             flat=('front', 'back', 'left', 'right', 'bottom'))
    play = parts.button(rec, 'play', (29, 2.2, 12), (31, 3.6, 12.6), '#C8C8C8')
    lamp = parts.light(rec, 'lamp', (34, 3.5, 12), (35, 4.5, 12), '#FF3A2A')

    c = m.clip('focused', 5.6)
    c.swing(lid, 0.1, 1.7, (-100, 0, 0), hold=1.0)
    c.pop(tape, 0.4, 1.0, (0, 9, 0), spin=(0, 360, 0))
    c.squash(rec, 1.82, 0.1, 0.35)
    c.tween(play, 'position', 1.95, 0.12, (0, 0, -0.5))
    c.tween(play, 'position', 3.2, 0.15, (0, 0, 0.5))
    c.show(lamp, [(1.97, 3.25)], lamp.out)
    c.show(title, [(2.6, 4.95)], title.out)
    c.tween(ship, 'position', 2.62, 0.02, ship.out)
    for t, (dx, dy) in ((2.9, (-6, 0)), (3.3, (0, 4)), (3.7, (9, 0)), (4.1, (0, -4)), (4.5, (-3, 0))):
        c.press(pad, t - 0.04, depth=0.35, dur=0.16)
        c.tween(ship, 'position', t, 0.3, (dx, dy, 0))
    c.tween(ship, 'position', 4.93, 0.02, tuple(-v for v in ship.out))
    c.hop(fm, 4.95, dur=0.5, height=2, squash=0.12)
    c.wiggle(mon, 5.0, 0.55, amp=(0, 0, 3), cycles=2)
    return m


def drawing(x, y, w, h):
    """A light pen's drawing program: a sun over a hill on the white page, the palette along the bottom."""
    pal = ('#000000', '#E03030', '#30C030', '#F0E030', '#3040E0', '#E040E0', '#30E0E0', '#F09030')
    ops = [R(x, y, w, h, '#F4F4F0'), C(x + w - 5, y + 4, 2.2, '#F0C020'), C(x + 6, y + h + 4, 10, '#40B040'),
           R(x, y + h - 3, w, 3, '#202020')]
    ops += [R(x + 1 + 3 * k, y + h - 2, 2, 1, c) for k, c in enumerate(pal) if 1 + 3 * k + 2 <= w]
    return ops


@card('moto')
def mo5(mid):
    m = Model(mid, 'Thomson MO/TO', DESK, note='a Thomson MO5 in charcoal, its MEMO5 cartridge in its slot and its '
              'light pen beside it, in front of a 1980s television showing a drawing program; its focused clip pops '
              'the cartridge up in a spin, then flies the light pen to the screen to stamp a heart, a star and a note '
              'on the drawing')
    case, key = '#2D2D2E', '#8C8984'
    desk = m.part('desk', (0, 0, 0))
    tv = monitor(desk, 'tv', 0, 0, -14, 40, 30, 22, '#B8B8B4', drawing, bezel='#2A2A2C', glass=(3, 2, 27, 17),
                 extra=[R(32, 3, 6, 21, '#3A3A3E'), C(35, 7, 1.7, '#C8C8C4'), C(35, 12, 1.7, '#C8C8C4'),
                        R(33, 16, 4, 1, '#E04030'), DOTS(33, 18, 4, 5, '#6A6A70')])
    # pivoted at its middle: squashed about its front edge, its back would spread into the television
    mo = desk.part('mo5', (0, 0, 0.5))
    mo.box((-21, 0, -13), (21, 7, -4), case, name='back',
           top=[R(2, 1, 11, 6, '#141416'), R(3, 3, 9, 2, '#050506'), T(16, 2, 'MO5', '#C5CC46'),
                VENTS(29, 1, 12, 5, 'base+0.8', period=2, vertical=True), T(21, 6, 'THOMSON', '#D8D8D8', tiny=True)],
           front=[H(0, 1, 42, 'base-0.5')])
    mo.box((-21, 0, -4), (21, 4, 14), case, name='deck',
           top=[R(2, 1, 38, 13, '#1A1A1B'), KEYS(3, 2, 36, 11, key, '#1A1A1B'), R(3, 12, 3, 1, '#E6EA6E'),
                R(31, 12, 5, 1, '#101010'), H(32, 12, 3, '#E8E8E8')],
           front=[H(0, 1, 42, 'base-0.6')])
    cart = parts.cartridge(mo, 'memo5', (-18, 3, -11), (-10, 10, -9), '#3A3A3E', label_face='front',
                           label={'bg': '#E8E2C8', 'art': ('#3060C0', '#F0C030', '#E04040')}, grip=False)
    pen = desk.part('pen', (24, 0.5, 2))
    pen.box((23.5, 0, -2), (24.5, 1, 6), '#2A2A2E', name='pen_body', rim=False,
            top=[R(0, 2, 1, 1, '#E8E2C8')], flat=('front', 'back', 'left', 'right', 'bottom'))
    pen.box((23.75, 0.25, -3), (24.25, 0.75, -2), '#C8C9CB', name='pen_tip', rim=False,
            flat=('front', 'back', 'left', 'right', 'top', 'bottom'))
    pen.box((23.8, 0, 6), (24.2, 0.4, 9), '#1A1A1C', name='pen_cord', rim=False,
            flat=('front', 'back', 'left', 'right', 'top', 'bottom'))
    x0, y0, x1, y1, z = tv.screen
    touches = ((6, 5), (13, 9), (20, 4))
    stamps = []
    for k, (rows, col) in enumerate((('heart', '#E03040'), ('star', '#3050E0'), ('note', '#B030B0'))):
        cx, cy = x0 + touches[k][0], y1 - touches[k][1]
        sprite = parts.SPRITES[rows]
        stamps.append(picture(tv, f'stamp{k}', tv.screen, [R(0, 0, 5, 5, '#F4F4F0'), S(0, 0, sprite, {'#': col})],
                              rect=(cx - 2.5, cy - 2.5, cx + 2.5, cy + 2.5)))
    tip = (24, 0.5, -3)
    at = [(x0 + tx - tip[0], y1 - ty - tip[1], z + 0.3 - tip[2]) for tx, ty in touches]

    c = m.clip('focused', 5.6)
    c.pop(cart, 0.1, 0.9, (0, 9, 0), spin=(0, 360, 0))
    c.squash(mo, 1.0, 0.08, 0.35)
    off = [(a[0] + 2, a[1] - 2, a[2] + 2.5) for a in at]
    pts = [(0, 10, 0), (at[0][0] + 9, at[0][1] - 1, at[0][2] + 4), at[0], off[0], at[1], off[1], at[2],
           (at[2][0] + 10, at[2][1] - 5, at[2][2] + 6), (0, 10, 0)]
    t0, dur = 1.15, 3.3
    c.path(pen, t0, dur, pts)
    for k, s in enumerate(stamps):
        t = t0 + (2 + 2 * k + 1) * dur / (len(pts) + 1) - 0.02
        c.show(s, [(t, 4.75 + 0.1 * k)], s.out)
        c.shake(tv, t, 0.25, amp=(0, 0, 0.25), cycles=3)
    c.hop(mo, 4.6, dur=0.5, height=2, squash=0.12)
    c.wiggle(tv, 4.7, 0.6, amp=(0, 0, 3), cycles=2)
    return m


def to8_menu(x, y, w, h):
    """The TO8D's start-up menu: its name on a pale band, the numbered choices on blue."""
    ops = [R(x, y, w, h, '#1A3AA8'), R(x, y, w, 6, '#A8C0F0'), T(x + 2, y, 'TO8D', '#102060')]
    for k in range(3):
        ops += [R(x + 2, y + 8 + 3 * k, 2, 2, '#F0D040'), H(x + 6, y + 9 + 3 * k, 14 - 3 * k, '#F0F0F0')]
    return ops


def sea(x, y, w, h):
    """A made-up sailing game: a sky and the sun over the sea's swell, the title."""
    ops = [R(x, y, w, h // 2, '#8AD0FF'), C(x + w - 5, y + 5, 2.2, '#FFE060'), R(x, y + h // 2, w, h - h // 2, '#2050C0')]
    ops += [H(x + (k * 5) % (w - 4), y + h // 2 + 2 + (k % 4) * 2, 3, '#6A9AF0') for k in range(8)]
    return ops + [T(x + 2, y + 1, 'VOILE', '#FFFFFF')]


BOAT = ['.w..', '.ww.', '.www', '.r..', 'bbbb']


@card('to8')
def to8(mid):
    m = Model(mid, 'Thomson TO8', DESK, note='a Thomson TO8D in off-white with its yellow ENT key and its drive in its '
              'right side, in front of its colour monitor showing the start-up menu; its focused clip skims a floppy '
              'out of the side in a spin and back, flickers the drive light, presses ENT and sails a made-up game\'s '
              'boat while the keys ripple')
    case = '#E3E3DC'
    desk = m.part('desk', (0, 0, 0))
    mon = monitor(desk, 'monitor', -2, 0, -17, 34, 30, 22, '#DCDBD2', to8_menu, inset=3, chin=8, bezel='#2A2A2C',
                  extra=[LED(28, 26, '#3AE060')])
    to = desk.part('to8d', (0, 0, 15))
    to.box((-24, 0, -15), (24, 9, -3), case, name='back',
           top=[VENTS(1, 1, 46, 6, 'base-0.8', period=2, vertical=True), R(10, 7, 9, 1, '#8FA8E6'),
                R(10, 8, 9, 3, '#141416')],
           right=[R(1, 2, 10, 5, '#141416'), H(2, 4, 8, '#000000'), R(9, 5, 2, 1, '#5A5A60')],
           front=[R(20, 0, 27, 5, '#2A2826'), T(22, 0, 'TO8D', '#F2F2EE'), LED(40, 2, '#3AE060'), LED(43, 2, '#5A2A2A')])
    keys = [R(2 + 5 * k, 1, 4, 1, '#C7C9CB') for k in range(5)]
    keys += [R(1, 3, 31, 11, '#9A9A96'), R(35, 9, 5, 1, '#C7C9CB'), P(37, 8, '#C7C9CB'),
             KEYS(40, 3, 7, 10, '#F0F0EC', '#9A9A96', stagger=False)]
    to.box((-24, 0, -3), (24, 4.5, 15), case, name='deck', top=keys, front=[H(0, 1, 48, 'base-0.5')])
    rows = key_rows(to, 'keys', -22, 7, 4.5, 11, 5, '#F0F0EC', '#9A9A96', pitch=2.0, h=0.5, step=0.12)
    ent = parts.button(to, 'ent', (8.5, 4.5, 4), (10.5, 5.3, 8), '#F2D45E')
    disk = parts.floppy(to, 'disk', 19.8, 4.2, -8.5, size=7, colour='#2A2C34', shutter='#B4B8BC', pivot=(19.8, 4.5, -8.5))
    busy = parts.light(to, 'busy', (24, 6, -12), (24, 7, -11), '#3AE060', face='right')
    x0, y0, x1, y1, z = mon.screen
    gw, gh = glass_size(mon)
    game = picture(mon, 'game', mon.screen, sea(0, 0, gw, gh))
    boat = figure(mon, 'boat', BOAT, {'w': '#FFFFFF', 'r': '#7A4A20', 'b': '#E03030'}, x0 + 3, y0 + 9, mon.screen)

    c = m.clip('focused', 5.6)
    c.slide(disk, 0.15, 1.6, (9.5, 0, 0), hold=1.0, ease_out='out_back')
    c.pop(disk, 0.5, 0.85, (2, 7, 2), spin=(0, 720, 0))
    c.squash(to, 1.77, 0.07, 0.35)
    c.show(busy, [(1.85, 2.0), (2.1, 2.3), (2.4, 2.55)], busy.out)
    c.press(ent, 2.05, depth=0.5, dur=0.2)
    c.show(game, [(2.25, 4.65)], game.out)
    c.tween(boat, 'position', 2.27, 0.02, boat.out)
    c.path(boat, 2.4, 2.1, [(4, 1, 0), (9, 0, 0), (14, 1, 0), (19, 0, 0), (10, 1, 0)])
    c.tween(boat, 'position', 4.63, 0.02, tuple(-v for v in boat.out))
    wave(c, rows, 2.6, gap=0.07)
    wave(c, rows, 3.5, gap=0.07, back=True)
    c.hop(to, 4.7, dur=0.5, height=2, squash=0.12)
    c.wiggle(mon, 4.8, 0.6, amp=(0, 0, 3), cycles=2)
    return m
