"""8-bit home computers with displays of their own (the Amstrad CPC, the BBC Micro, the TRS-80, the Apple II) or a
television or monitor of their time. computers_8bit.py has the pieces they share and the machines in front of the
portable television."""
import math

from craft import DESK, BTN, C, DOTS, H, LABEL, LED, P, PICTURE, R, S, SLOT, STRIPES, T, VENTS, Model, font, parts
from systems import card
from systems.computers_8bit import (BANDS, CT, MINI, flicker, floppy525, figure, key_rows, krow, monitor,
                                    overlay, recorder, side_trip, sprite, television, text_screen, type_on, wave)


def venetian(display, name, picture, n=4, layer=0, bg='#000000'):
    """A picture coming in a line at a time down every block of n lines, as a computer whose screen memory isn't in
    the order of its lines draws a loading screen: n pictures, the k-th with lines 0 to k of every block."""
    def stage(k):
        def paint(x, y, w, h):
            return picture(x, y, w, h) + [R(x, y + j, w, 1, bg) for j in range(h) if j % n > k]
        return paint
    return [overlay(display, f'{name}{k}', stage(k), layer=layer + k, colour=bg) for k in range(n)]


def circle(amp, turns=2):
    """A stick stirred round turns times, leaning out from upright and back again."""
    def fn(u):
        e, a = math.sin(math.pi * u), 2 * math.pi * turns * u
        return amp * e * math.sin(a), 0, amp * e * math.cos(a)
    return fn


def holds(c, parts_, t1):
    """Shows each of parts_ from its own start time to t1: parts_ = [(part, t_on), ...]."""
    for p, on in parts_:
        c.show(p, [(on, t1)], p.out)


# -- the Amstrad CPC 464 ----------------------------------------------------------------------------------------------
CPC = dict(blue='#000080', yellow='#FFFF00', white='#FFFFFF', black='#000000', red='#FF0000', orange='#FF8000',
           cyan='#00FFFF', magenta='#FF00FF', purple='#8000FF', sky='#0080FF', green='#00C000')


def _cpc_title(x, y, w, h):
    """The made-up game's loading screen in Mode 0's fat pixels: a sunset sky, the sun on the sea, its title."""
    ops = [BANDS(x, y, w, 12, (CPC['blue'], CPC['purple'], CPC['magenta'], CPC['red'], CPC['orange']),
                 (3, 2, 2, 2, 3)),
           C(x + w / 2, y + 12, 4, CPC['yellow']), R(x, y + 12, w, h - 12, CPC['blue']),
           CT(x, y + 1, w, 'ROCKET', CPC['white'])]
    ops += [H(x + 4 + (j % 2) * 3, y + 14 + 2 * j, w - 8 - (j % 2) * 6, CPC['sky']) for j in range(3)]
    return ops


@card('amstradcpc')
def amstradcpc(mid):
    m = Model(mid, 'Amstrad CPC 464', DESK, note='a CPC 464, its datacorder in its right end and its colourful keys, '
              'in front of its CTM644 monitor; its focused clip ejects the cassette in a roll and back, types RUN", '
              'presses PLAY and draws the loading screen a line at a time down each block of lines')
    case = '#36383A'
    desk = m.part('desk', (0, 0, 0))
    rest = text_screen(CPC['blue'], CPC['blue'], CPC['yellow'], ['AMSTRAD 64K MICROCOMPUTER (V1)', '(C)1984 AMSTRAD',
                                                                 'BASIC 1.0', 'READY'], bw=1, bh=1,
                       cursor=CPC['yellow'])
    mon = monitor(desk, -5, 0, -2, rest, case='#3A3C3E', bezel='#1A1A1C', chin=5,
                  controls=lambda y, w: [MINI(3, y + 1, 'AMSTRAD', '#C8C8CC'), MINI(w - 13, y + 1, 'CTM644', '#8A8C90'),
                                         LED(w - 4, y + 1, '#E83020')])
    cpc = desk.part('cpc', (0, 0, 10))
    top = [R(1, 2, 40, 14, '#1E1F22'), R(2, 0, 16, 2, '#283048'), MINI(3, 0, 'CPC 464', '#6078EC'),
           R(20, 0, 2, 1, '#E23430'), R(23, 0, 2, 1, '#3CB050'), R(26, 0, 2, 1, '#3A68DC')]
    cpc.box((-27, 0, 2), (15, 3, 18), case, name='cpc_deck', top=top, front=[H(1, 1, 40, 'base-0.8')])
    cpc.box((-27, 3, 2), (15, 4.2, 4), case, name='cpc_ridge', top=[VENTS(1, 0, 40, 2, 'base-1', period=2,
                                                                            vertical=True)])
    pal = {'k': '#2E3034', 'g': '#3CAC4C', 'r': '#E22E26', 'b': '#3264C4', '.': '#1E1F22'}
    pad = (31, 3, 2, 'b')    # the blue function keys' pad
    rows = key_rows(cpc, 'keys', -26, 3, 17, [krow(40, (7, 1, 14, 'k'), (24, 1, 4, 'g'), pad),
                                               krow(40, (0, 1, 5, 'g'), (6, 6, 2, 'k'), (24, 1, 5, 'g'), pad),
                                               krow(40, (0, 1, 3, 'g'), (4, 7, 2, 'k'), (25, 1, 4, 'b'), pad),
                                               krow(40, (0, 1, 3, 'g'), (4, 7, 2, 'k'), (25, 1, 4, 'b'), pad),
                                               krow(40, (0, 1, 2, 'r'), (3, 8, 2, 'k'), (27, 1, 2, 'g'), pad)],
                    pal, depth=2, pitch=3)
    rec = recorder(desk, 'datacorder', 21, 0, 10, w=12, d=16, h=4, colour=case, plate='#4A4C52', reels=True)
    press = overlay(mon, 'press', text_screen(CPC['blue'], CPC['blue'], CPC['yellow'],
                                              ['READY', 'RUN"', 'PRESS PLAY THEN ANY KEY:'], bw=1, bh=1), layer=0)
    loading = overlay(mon, 'loading', text_screen(CPC['blue'], CPC['blue'], CPC['yellow'],
                                                  ['RUN"', 'PRESS PLAY THEN ANY KEY:', 'LOADING ROCKET BLOCK 1'],
                                                  bw=1, bh=1), layer=1)
    blinds = venetian(mon, 'screen', _cpc_title, n=4, layer=2, bg=CPC['black'])
    rocket = figure(mon, 'rocket', ['.#.', '###', '#.#'], {'#': CPC['white']}, 4, 13, layer=8)

    c = m.clip('focused', 6.0)
    c.press(rec.stop, 0.1, depth=0.5)
    c.swing(rec.lid, 0.22, 1.3, (-72, 0, 0), hold=0.7)
    c.pop(rec.tape, 0.52, 0.7, (11, 6, 0), spin=(0, 0, -360))
    c.squash(rec, 1.52, 0.12, 0.35)
    type_on(c, rows, 1.6, (3, 3, 1, (1, 4), 2), gap=0.1)
    c.show(press, [(2.1, 2.7)], press.out)
    c.tween(rec.play, 'position', 2.4, 0.12, (0, -0.6, 0))
    c.press(rows[0], 2.55, depth=0.35)
    c.show(loading, [(2.7, 3.1)], loading.out)
    for reel in rec.reels:
        c.turn(reel, 2.5, 2.4, (0, -720, 0), ease='linear')
    holds(c, [(b, 3.1 + 0.3 * k) for k, b in enumerate(blinds)], 5.5)
    c.show(rocket.show, [(4.3, 5.45)], rocket.out)
    c.path(rocket, 4.35, 1.0, [(0, 3, 0), (2, 7, 0), (5, 10, 0)])
    c.tween(rec.play, 'position', 4.9, 0.12, (0, 0.6, 0))
    c.press(rec.stop, 4.85, depth=0.5)
    wave(c, rows, 5.4, step=0.05, depth=0.3)
    c.wiggle(mon, 5.45, 0.5, amp=(0, 0, 2.5), cycles=2)
    return m


# -- the BBC Micro ----------------------------------------------------------------------------------------------------
TTX = dict(black='#000000', red='#FF2020', green='#20FF20', yellow='#FFFF20', blue='#2020FF', magenta='#FF20FF',
           cyan='#20FFFF', white='#FFFFFF')


def TALL(x, y, s, c):
    """Text in the 3x5 font at double height, as teletext's double-height lines are."""
    def paint(cv):
        col = cv.col(c)
        X, Y = cv.X(x), cv.Y(y)
        for dx, dy in font.pixels(s):
            cv.put(X + dx, Y + 2 * dy, col)
            cv.put(X + dx, Y + 2 * dy + 1, col)
    return paint


def _bbc_title(x, y, w, h):
    """The made-up game's Mode 7 title: a band of mosaic blocks, its name in double height, a line under it."""
    ops = [R(x, y, w, h, TTX['black'])]
    ops += [R(x + 2 * i, y + 1 + (i % 2), 2, 2, (TTX['red'], TTX['yellow'], TTX['green'], TTX['cyan'])[i % 4])
            for i in range(w // 2)]
    ops += [TALL(x + (w - 19) // 2, y + 5, 'ROCKS', TTX['yellow']), MINI(x + 3, y + 16, 'PRESS SPACE', TTX['cyan'])]
    return ops


def _bbc_game(x, y, w, h):
    """The game in Mode 2: rocks in the sixteen colours' first eight, a ground."""
    ops = [R(x, y, w, h, TTX['black']), R(x, y + h - 2, w, 2, TTX['green'])]
    ops += [R(x + i, y + j, 4, 2, c) for i, j, c in ((3, 4, TTX['red']), (15, 7, TTX['magenta']),
                                                      (8, 11, TTX['yellow']), (19, 13, TTX['red']))]
    return ops


@card('bbcmicro')
def bbcmicro(mid):
    m = Model(mid, 'BBC Micro', DESK, note='a Model B, a twin disk drive on its back half and a Microvitec Cub on '
              'the drive; its focused clip slides a floppy out of drive 0, flips it and pushes it home, turns the '
              'latch, boots with SHIFT and BREAK while the drive\'s light flickers to a teletext title, and plays')
    case = '#D6CDB6'
    desk = m.part('desk', (0, 0, 0))
    bbc = desk.part('bbc', (0, 0, 6))
    panel = [R(1, 15, 38, 16, '#1C1A18'), R(2, 15, 10, 2, '#6A6458'), DOTS(3, 15, 8, 2, '#2A2622'),
             MINI(26, 15, 'BBC', '#E8E0C8'), LED(3, 30, '#5A1410'), LED(6, 30, '#5A1410'), LED(9, 30, '#5A1410')]
    bbc.box((-20, 0, -10), (20, 5, 22), case, name='bbc_case', top=panel, front=[H(1, 1, 38, 'base-0.6')])
    pal = {'k': '#2A2826', 'r': '#C83A2E', 'b': '#7A5434', '.': '#121110'}
    rows = key_rows(bbc, 'keys', -18, 5, 20.5, ['.........kkkkkkkkkkkkkkkkkk',
                                                'k.kkk.k.k.k.k.k.k.k.k.k.kkk.k.b',
                                                'k.kk.k.k.k.k.k.k.k.k.k.k.k.kkkk',
                                                'kk.k.k.k.k.k.k.k.k.k.k.k.k.k.b.b',
                                                'k.k.k.k.k.k.k.k.k.k.k.k.k.k.b.b',
                                                '....r.r.r.r.r.r.r.r.r.r.k'], pal, depth=1, pitch=2)
    drive = desk.part('drive', (0, 5, -2))
    bay = [R(1, 1, 15, 5, '#3A3632'), SLOT(3, 3, 11, 1), LED(14, 1, '#5A1410')]
    drive.box((-17, 5, -10), (17, 12, 5), case, name='drive_case',
              front=bay + [op for op in (R(18, 1, 15, 5, '#3A3632'), SLOT(20, 3, 11, 1), LED(31, 1, '#5A1410'))],
              top=[H(1, 3, 32, 'base-0.6')])
    # the latch lies across the slot at rest: it turns up about its top right corner, clear of the disk, and the
    # disk comes all the way out before it flips, clear of the latch standing in front of the slot
    latch = drive.part('latch', (-6.5, 8.8, 5))
    latch.box((-10.5, 8.2, 5), (-6.5, 8.8, 5.6), '#B8B0A0', name='latch_lever', rim=False)
    busy = parts.light(drive, 'busy', (-3.5, 10.5, 0), (-2.5, 11.5, 5), '#FF3020')
    disk = floppy525(drive, 'disk', -8.5, 8.3, -0.6, standing=False)
    boot = text_screen(TTX['black'], TTX['black'], TTX['white'], ['BBC COMPUTER 32K', 'ACORN DFS', 'BASIC',
                                                                  ('>', TTX['white'], True)], cursor=TTX['white'])
    cub = monitor(desk, 0, 12, 5, boot, case='#9E8E6C', bezel='#3A3029', chin=5, d=18,
                  controls=lambda y, w: [MINI(3, y + 1, 'CUB', '#E8E0C8'), R(w - 6, y + 1, 3, 2, '#C83A2E')])
    title = overlay(cub, 'title', _bbc_title, layer=0)
    game = overlay(cub, 'game', _bbc_game, layer=1)
    ship = sprite(cub, 'ship', ['.#.', '###'], {'#': TTX['cyan']}, TTX['black'], 4, 15, layer=3)

    c = m.clip('focused', 6.0)
    c.slide(disk, 0.1, 1.3, (0, 0, 12), hold=0.5)
    c.pop(disk, 0.45, 0.6, (0, 6, 2), spin=(360, 0, 0))
    c.squash(drive, 1.42, 0.08, 0.3)
    # up before the disk moves, and on its way down by the time the thump's rebound stretches the drive, which would
    # press it into the monitor's face
    c.tween(latch, 'rotation', 0.0, 0.12, (0, 0, -90))
    c.tween(latch, 'rotation', 1.45, 0.2, (0, 0, 90), ease='out_back')
    type_on(c, rows, 1.9, ((1, 5),), gap=0.3, depth=0.4, dur=0.25)
    c.show(busy, [(2.1, 2.3), (2.4, 2.5), (2.6, 2.9), (3.0, 3.1), (3.2, 3.5)], busy.out)
    c.show(title, [(2.4, 3.8)], title.out)
    type_on(c, rows, 3.6, (0,), depth=0.4)
    c.show(game, [(3.8, 5.4)], game.out)
    c.show(ship.show, [(3.85, 5.35)], ship.out)
    type_on(c, rows, 3.9, (1, 1, 2, 1, 2, 2), gap=0.22)
    c.path(ship, 3.9, 1.4, [(5, 0, 0), (10, 0, 0), (16, 0, 0), (9, 0, 0)])
    type_on(c, rows, 5.3, (5, 4, 3), gap=0.08)
    c.wiggle(cub, 5.4, 0.55, amp=(0, 0, 3), cycles=2)
    return m


# -- the TI-99/4A -----------------------------------------------------------------------------------------------------
TMS = dict(black='#000000', green='#21C842', lgreen='#5EDC78', dblue='#5455ED', lblue='#7D76FC', dred='#D4524D',
           cyan='#42EBF5', red='#FC5554', lred='#FF7978', yellow='#D4C154', lyellow='#E6CE80', dgreen='#21B03B',
           magenta='#C95BBA', grey='#CCCCCC', white='#FFFFFF')
TMS_BARS = ('dblue', 'lblue', 'dred', 'cyan', 'red', 'lred', 'yellow', 'lyellow', 'dgreen', 'magenta', 'grey',
            'green', 'lgreen')


def _ti_title(x, y, w, h):
    """The master title screen: its colour bars top and bottom, the TI mark, the name and the prompt."""
    ops = [R(x, y, w, h, TMS['cyan'])]
    for k, name in enumerate(TMS_BARS):
        ops += [R(x + 2 * k, y + 1, 2, 2, TMS[name]), R(x + 2 * k, y + h - 3, 2, 2, TMS[name])]
    ops += [R(x + 10, y + 4, 6, 5, TMS['black']), R(x + 11, y + 5, 4, 3, TMS['cyan']), MINI(x + 11, y + 5, 'TI',
                                                                                              TMS['black']),
            MINI(x + 1, y + 10, 'TEXAS INSTRUMENTS', TMS['black'], maxw=w - 2),
            MINI(x + 4, y + 14, 'READY-PRESS ANY KEY', TMS['black'], maxw=w - 5)]
    return ops


def _ti_menu(x, y, w, h):
    ops = [R(x, y, w, h, TMS['cyan']), MINI(x + 1, y + 1, 'TEXAS INSTRUMENTS', TMS['black'], maxw=w - 2)]
    ops += [MINI(x + 1, y + 7, 'PRESS', TMS['black']), MINI(x + 1, y + 11, '1 FOR TI BASIC', TMS['black'], maxw=w - 2),
            MINI(x + 1, y + 15, '2 FOR COMET', TMS['black'], maxw=w - 2)]
    return ops


def _ti_game(x, y, w, h):
    ops = [R(x, y, w, h, TMS['black']), CT(x, y + 1, w, 'COMET', TMS['lyellow'])]
    ops += [P(x + i, y + j, TMS['white']) for i, j in ((3, 9), (20, 8), (11, 12), (23, 15), (6, 16), (16, 18))]
    ops.append(C(x + 20, y + 13, 2.2, TMS['magenta']))
    return ops


@card('ti99')
def ti99(mid):
    m = Model(mid, 'TI-99/4A', DESK, note='the silver and black TI-99/4A with its two joysticks, in front of a '
              'woodgrain television; its focused clip slides the command module out, flips it and back into its '
              'slot, goes from the colour bars to the menu on 2 and steers a ship on the joystick')
    alu, black = '#C9CACB', '#1E1E20'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -4, _ti_title, wood=True)
    ti = desk.part('ti', (2, 0, 10))
    ti.box((-20, 0, 0.5), (24, 1.6, 19.5), black, name='ti_base')
    top = [R(1, 4, 34, 15, '#141416'), R(1, 1, 20, 2, black), MINI(2, 1, 'TEXAS INSTRUMENTS', '#E8E8E4', maxw=18),
           LED(24, 1, '#5A1410'), R(36, 5, 7, 13, '#141416'), R(37, 6, 5, 2, '#050506')]
    ti.box((-20.5, 1.6, 0), (24.5, 4, 20), alu, name='ti_top', top=top, front=[H(1, 0, 43, 'base+0.6')])
    rows = key_rows(ti, 'keys', -19, 4, 18.5, [krow(33, (5, 1, 20, 'k')), krow(33, (1, 11, 2, 'k')),
                                                krow(33, (0, 11, 2, 'k')), krow(33, (1, 11, 2, 'k'))],
                    {'k': black, '.': '#141416'}, depth=2, pitch=3)
    power = parts.light(ti, 'power', (3.5, 4, 1.5), (4.5, 4, 2.5), '#FF3020', face='top')
    module = ti.part('module', (19.5, 4, 9))
    module.box((16.5, 3.2, 5), (22.5, 4.6, 14), '#2E2E30', name='module_case',
               top=[R(1, 1, 4, 7, '#141416'), LABEL(1, 2, 4, 5, bg='#F06028', art=('#202040', '#F0E040', '#3060C0'))])
    joys = []
    for k, jx in enumerate((-15, -7)):
        joys.append(parts.joystick(desk, f'joy{k}', jx, 0, 27, base='#26262A', stick_colour='#141416', knob='#141416',
                                   button='#D03028', size=6, height=4))
    menu = overlay(tv, 'menu', _ti_menu, layer=0, colour=TMS['cyan'])
    game = overlay(tv, 'game', _ti_game, layer=1)
    ship = sprite(tv, 'ship', ['.#.', '###', '#.#'], {'#': TMS['lgreen']}, TMS['black'], 4, 15, layer=3)

    c = m.clip('focused', 5.8)
    c.slide(module, 0.1, 1.2, (0, 2, 9), hold=0.45)
    c.pop(module, 0.42, 0.55, (0, 6, 0), spin=(0, 360, 0))
    c.squash(ti, 1.32, 0.1, 0.35)
    c.show(power, [(1.4, 5.6)], power.out)
    type_on(c, rows, 1.55, (2,), depth=0.4)
    c.show(menu, [(1.7, 2.45)], menu.out)
    type_on(c, rows, 2.25, (3,), depth=0.4)
    c.show(game, [(2.45, 5.3)], game.out)
    c.show(ship.show, [(2.5, 5.25)], ship.out)
    # the stick pushed forward, right, back and left, the ship steering round a square after it
    for k, tilt in enumerate(((-18, 0, 0), (0, 0, -18), (18, 0, 0), (0, 0, 18))):
        c.swing(joys[0].stick, 2.6 + 0.55 * k, 0.5, tilt, hold=0.2)
    c.path(ship, 2.6, 2.2, [(0, 5, 0), (9, 5, 0), (9, 0, 0)])
    c.presses(joys[0].fire, (3.0, 3.55, 4.1), depth=0.4)
    c.hop(joys[1], 4.7, dur=0.5, height=3, squash=0.18)
    c.wiggle(joys[1].stick, 4.95, 0.6, amp=(18, 0, 10), cycles=2)
    c.press(joys[1].fire, 5.2, depth=0.4)
    wave(c, rows, 5.1, step=0.06, depth=0.3)
    return m


# -- the MSX machines -------------------------------------------------------------------------------------------------
def _msx_basic(lines, fkeys=True):
    """MSX BASIC's screen in the TMS9918's dark blue: its banner, Ok and the cursor, the function keys' names along
    the bottom."""
    def picture(x, y, w, h):
        ops = [R(x, y, w, h, TMS['dblue'])]
        ty = y + 2
        for text in lines:
            ops.append(MINI(x + 2, ty, text, TMS['white'], maxw=w - 3))
            ty += 4
        ops += [T(x + 2, ty, 'OK', TMS['white']), R(x + 10, ty, 3, 5, TMS['white'])]
        if fkeys:
            ops += [R(x + 1 + 5 * k, y + h - 4, 4, 3, TMS['white']) for k in range(5)]
            ops += [MINI(x + 2 + 5 * k, y + h - 4, n, TMS['dblue']) for k, n in enumerate(('C', 'A', 'G', 'L', 'R'))]
        return ops
    return picture


def _msx_game(title, sky, ground):
    def picture(x, y, w, h):
        ops = [R(x, y, w, h, sky), R(x, y + h - 5, w, 5, ground), CT(x, y + 2, w, title, TMS['white'])]
        ops += [R(x + i, y + h - 7, 3, 2, TMS['dgreen']) for i in (2, 9, 17, 22)]
        return ops
    return picture


def tv_chin(y, w):
    """A television's controls under its screen: the speaker's slots, two knobs, the power lamp."""
    return [VENTS(2, y + 1, 9, 2, '#0A0A0C', period=2, vertical=True), BTN(w - 11, y, '#4A4C52', 3),
            BTN(w - 7, y, '#4A4C52', 3), LED(w - 3, y + 1, '#E83020')]


@card('msx1')
def msx1(mid):
    m = Model(mid, 'MSX', DESK, note='a Philips VG-8020 in front of a black television; its focused clip lifts the '
              'cartridge lid, flips a cartridge up out of its slot and back, rocks the power switch and plays the '
              'game on the cursor keys')
    desk = m.part('desk', (0, 0, 0))
    tv = monitor(desk, -2, 0, -3, _msx_basic(['MSX BASIC VERSION 1.0', 'COPYRIGHT 1983 BY MICROSOFT']),
                 case='#1E1E21', bezel='#0E0E10', chin=4, controls=tv_chin, name='tv')
    msx = desk.part('msx', (0, 0, 11))
    msx.box((-20, 0, 0), (20, 2, 22), '#B4B2A9', name='msx_base', front=[H(1, 1, 38, 'base-0.6')])
    msx.box((-20, 2, 0), (20, 5.5, 6), '#C5C6C4', name='msx_back',
            top=[MINI(17, 1, 'PHILIPS', '#3A3A40'), R(27, 1, 9, 3, '#2A2A2E'), MINI(28, 1, 'MSX', '#E8E8E8'),
                 LED(37, 1, '#C83028'), LED(37, 3, '#2A7038')])
    deck = [R(2, 0, 34, 1, '#202124')] + [R(2 + 4 * k, 0, 3, 1, '#4A4B50') for k in range(5)]
    msx.box((-20, 2, 6), (20, 3.5, 22), '#2F3033', name='msx_deck', top=deck)
    pal = {'l': '#9A988E', 'd': '#3B3C40', 'a': '#141416', '.': '#202124'}
    rows = key_rows(msx, 'keys', -19, 3.5, 21.5, [krow(38, (2, 1, 3, 'd'), (6, 1, 17, 'l'), (24, 1, 3, 'd'),
                                                       (31, 1, 2, 'a')),
                                                  krow(38, (0, 1, 4, 'd'), (5, 7, 2, 'l'), (29, 1, 2, 'a'),
                                                       (33, 1, 2, 'a')),
                                                  krow(38, (0, 1, 3, 'd'), (4, 8, 2, 'l'), (31, 1, 2, 'a')),
                                                  krow(38, (0, 1, 2, 'd'), (3, 9, 2, 'l')),
                                                  krow(38, (0, 10, 2, 'l'))], pal, depth=2, pitch=3)
    lid = msx.part('lid', (-12, 5.5, 0.5))
    lid.box((-19, 5.52, 0.5), (-5, 6.3, 5.5), '#141416', name='lid_cover', top=[H(1, 2, 12, '#2A2A2E')])
    cart = msx.part('cart', (-12, 2.5, 3))
    cart.box((-16, 2.5, 2.2), (-8, 5.4, 3.8), '#2A2A2E', name='cart_case',
             front=[R(1, 0, 6, 2, '#CE2228'), MINI(2, 0, 'ROM', '#FFF8EC')])
    rocker = msx.part('rocker', (20.3, 3.5, 15))
    rocker.box((20, 2.6, 13.5), (20.7, 4.4, 16.5), '#141416', name='rocker_switch', rim=False)
    blank = overlay(tv, 'blank', layer=0, colour=TMS['black'])
    title = overlay(tv, 'title', _msx_game('HOPPA', TMS['lblue'], TMS['green']), layer=1)
    hopper = sprite(tv, 'hopper', ['.##.', '####', '#..#'], {'#': TMS['red']}, TMS['lblue'], 3, 12, layer=3)

    c = m.clip('focused', 5.6)
    c.swing(lid, 0.1, 1.4, (-85, 0, 0), hold=0.75)
    c.pop(cart, 0.42, 0.75, (0, 10, 1), spin=(0, 360, 0))
    c.squash(msx, 1.52, 0.08, 0.35)
    c.swing(rocker, 1.6, 0.5, (0, 0, 24), hold=0.15)
    c.show(blank, [(1.7, 2.0)], blank.out)
    c.show(title, [(2.0, 5.1)], title.out)
    c.show(hopper.show, [(2.05, 5.05)], hopper.out)
    for t, r in ((2.3, 1), (2.7, 1), (3.1, 2), (3.6, 1), (4.0, 0), (4.4, 1)):
        c.press(rows[r], t, depth=0.4)
    c.path(hopper, 2.3, 2.4, [(5, 0, 0), (10, 0, 0), (12, 0, 0), (17, 0, 0), (20, 0, 0)])
    for t in (3.1, 4.0):
        c.hop(hopper, t, dur=0.45, height=5, squash=0.0)
    wave(c, rows, 5.0, step=0.06, depth=0.3, back=True)
    return m


def _msx2_logo(x, y, w, h):
    """The MSX2's start: its name big over the blue, the 2 in yellow."""
    return [R(x, y, w, h, TMS['dblue']), CT(x, y + 5, w - 4, 'MSX', TMS['white']),
            T(x + w - 9, y + 5, '2', TMS['lyellow']), H(x + 4, y + 12, w - 8, TMS['lblue']),
            MINI(x + 5, y + 14, 'PHILIPS', TMS['white'])]


@card('msx2')
def msx2(mid):
    m = Model(mid, 'MSX2', DESK, note='a Philips VG-8235, its keyboard in front of the main unit with the 3.5 drive '
              'in its right end, a Philips monitor on it showing the MSX2 logo; its focused clip ejects the disk in a '
              'flip and back, flickers FDD BUSY while Disk BASIC comes up, and plays the game')
    case, deck, dark = '#3C3D40', '#6C6D71', '#2E2F32'
    desk = m.part('desk', (0, 0, 0))
    main = desk.part('main', (0, 0, 3))
    main.box((-19, 0, -4), (19, 5, 10), dark, name='main_case',
             front=[R(1, 1, 36, 3, '#232427'), MINI(2, 1, 'PHILIPS', '#C8C8CC'), LED(24, 2, '#5A1410'),
                    LED(27, 2, '#1A4020'), LED(30, 2, '#5A3A10'), R(33, 1, 3, 2, '#141416')],
             top=[MINI(28, 11, 'VG-8235', '#8A8C90')],
             right=[R(2, 1, 10, 3, '#141416'), H(3, 2, 8, '#050506'), R(9, 3, 2, 1, '#3A3A40')])
    fdd = parts.light(main, 'fdd', (11.5, 2, 0), (12.5, 3, 10), '#FFB020')
    disk = parts.floppy(main, 'disk', 14.5, 2.4, 3.5, size=8, colour='#2E5AC0')
    eject = main.part('eject', (19, 1.5, 4))
    eject.box((19, 1.2, 3.4), (19.4, 1.8, 4.6), '#3A3A40', name='eject_button', rim=False)
    mon = monitor(desk, 0, 5, 11, _msx2_logo, case='#38393C', bezel='#141416', chin=4, d=15,
                  controls=lambda y, w: [R(2, y, w - 4, 3, '#5A5C62'), MINI(3, y, 'PHILIPS', '#E8E8EC'),
                                         LED(w - 4, y + 1, '#3AE060')])
    kb = desk.part('keyboard', (0, 0, 20))
    kb.box((-20, 0, 13), (20, 2.5, 27), case, name='kb_case', top=[R(1, 1, 38, 12, deck)])
    pal = {'l': '#ABA594', 'd': '#3E3F42', 'a': '#141416', '.': deck}
    rows = key_rows(kb, 'keys', -19, 2.5, 26, [krow(38, (3, 1, 2, 'd'), (6, 1, 18, 'l'), (25, 1, 2, 'd'),
                                                    (31, 1, 2, 'a')),
                                               krow(38, (0, 1, 4, 'd'), (5, 7, 2, 'l'), (27, 1, 2, 'd'),
                                                    (29, 1, 2, 'a'), (33, 1, 2, 'a')),
                                               krow(38, (0, 1, 3, 'd'), (4, 8, 2, 'l'), (31, 1, 2, 'a')),
                                               krow(38, (0, 10, 2, 'l'), (31, 2, 2, 'd'))], pal, depth=2, pitch=3)
    basic = overlay(mon, 'basic', _msx_basic(['MSX BASIC VERSION 2.0', 'DISK BASIC VERSION 1.0']), layer=0)
    title = overlay(mon, 'title', _msx_game('CLIMB', TMS['dblue'], TMS['magenta']), layer=1)
    climber = sprite(mon, 'climber', ['.#.', '###', '#.#'], {'#': TMS['lyellow']}, TMS['dblue'], 4, 12, layer=3)

    c = m.clip('focused', 5.6)
    c.press(eject, 0.1, depth=0.3, axis=(-1, 0, 0))
    # leaning back only a little: the monitor stands on the main unit just left of the slot
    side_trip(c, disk, 0.2, 1.2, (8.5, 0, 0), up=8, lean=2.5)
    c.squash(main, 1.42, 0.08, 0.3)
    c.show(fdd, [(1.5, 1.7), (1.8, 1.9), (2.0, 2.4), (2.5, 2.6), (2.7, 3.0)], fdd.out)
    c.show(basic, [(1.5, 2.6)], basic.out)
    c.show(title, [(2.6, 5.1)], title.out)
    c.show(climber.show, [(2.65, 5.05)], climber.out)
    type_on(c, rows, 2.8, (0, 1, 1, 2, 1, 0), gap=0.32)
    c.path(climber, 2.8, 2.0, [(4, 2, 0), (8, 4, 0), (13, 4, 0), (17, 1, 0)])
    wave(c, rows, 4.95, step=0.06, depth=0.3)
    c.wiggle(mon, 5.0, 0.5, amp=(0, 0, 2.5), cycles=2)
    return m


def _shots(k):
    def picture(x, y, w, h):
        return [R(x, y, w, h, '#000000')] + [R(x + 1, y + j, 1, 2, TMS['lyellow']) for j in range(k, h, 4)]
    return picture


def _turbor_logo(x, y, w, h):
    """The turbo R's start: MSX big in white on black, turbo R in red under it."""
    return [R(x, y, w, h, '#000000'), CT(x, y + 4, w, 'MSX', TMS['white']), H(x + 5, y + 10, w - 10, TMS['dred']),
            MINI(x + 7, y + 12, 'TURBO R', TMS['red'])]


@card('msxturbor')
def msxturbor(mid):
    m = Model(mid, 'MSX turbo R', DESK, note='a Panasonic FS-A1GT, its glossy black band and its 3.5 drive in its '
              'right end, in front of a television showing the turbo R logo; its focused clip spins a disk out of the '
              'drive and back, lights the R800 lamp for the game, flicks the autofire slider and fires away')
    case, band = '#5C6166', '#1F201E'
    desk = m.part('desk', (0, 0, 0))
    tv = monitor(desk, -2, 0, -3, _turbor_logo, case='#2A2B2E', bezel='#121214', chin=4, controls=tv_chin, name='tv')
    tr = desk.part('turbor', (0, 0, 11))
    tr.box((-20, 0, 0), (20, 3, 22), case, name='tr_case', top=[R(1, 9, 38, 13, '#3A3E42')],
           right=[R(5, 0, 10, 2, '#141416'), H(6, 1, 8, '#050506')])
    tr.box((-20.5, 3, 5), (20.5, 4.5, 8.5), band, name='tr_band',
           top=[MINI(1, 1, 'A1GT', '#C8C8CC'), LED(30, 1, '#1A3A20'), LED(33, 1, '#3A2A10'),
                R(22, 1, 5, 2, '#38393C')],
           front=[H(1, 0, 39, 'base+1.5')])
    tr.box((-20, 3, 0), (20, 5.5, 5), case, name='tr_back', top=[VENTS(1, 1, 38, 3, 'base-0.8', period=2)])
    r800 = parts.light(tr, 'r800', (10, 4.5, 6), (11, 4.5, 7), '#40FF60', face='top')
    fdd = parts.light(tr, 'fdd', (13, 4.5, 6), (14, 4.5, 7), '#FFB020', face='top')
    slider = tr.part('slider', (4.5, 4.5, 6.75))
    slider.box((3.8, 4.52, 6.1), (5.2, 5.1, 7.4), '#D7D6D3', name='slider_knob', rim=False)
    pal = {'l': '#D7D6D3', 'm': '#9FA19A', '.': '#3A3E42'}
    rows = key_rows(tr, 'keys', -19, 3, 21.5, [krow(38, (3, 1, 3, 'm'), (7, 1, 17, 'l'), (25, 1, 3, 'm'),
                                                    (31, 1, 2, 'm')),
                                               krow(38, (0, 1, 4, 'm'), (5, 7, 2, 'l'), (29, 1, 2, 'm'),
                                                    (33, 1, 2, 'm')),
                                               krow(38, (0, 1, 3, 'm'), (4, 8, 2, 'l'), (31, 1, 2, 'm')),
                                               krow(38, (0, 11, 2, 'l'), (34, 1, 2, 'm'))], pal, depth=2, pitch=3)
    disk = parts.floppy(tr, 'disk', 15.5, 1.2, 11, size=8, colour='#D8DAE0')
    title = overlay(tv, 'title', _msx_game('BLITZ', '#000000', TMS['dred']), layer=0, colour='#000000')
    shots = [overlay(tv, f'shots{k}', _shots(k), area=(13, 4, 3, 9), layer=1 + k) for k in (0, 2)]
    ship = sprite(tv, 'ship', ['.#.', '###', '#.#'], {'#': TMS['cyan']}, '#000000', 12, 13, layer=4)

    c = m.clip('focused', 5.6)
    # out towards the front as well, so the spinning disk's corners clear the band's overhanging end as it rises
    side_trip(c, disk, 0.1, 1.3, (8.5, 0, 3), up=9, lean=8, spin=(0, 720, 0))
    c.squash(tr, 1.42, 0.08, 0.3)
    c.show(fdd, [(1.5, 1.7), (1.8, 2.2), (2.3, 2.4), (2.5, 2.8)], fdd.out)
    c.show(r800, [(2.85, 5.3)], r800.out)
    c.show(title, [(2.85, 5.25)], title.out)
    c.show(ship.show, [(2.9, 5.2)], ship.out)
    c.tween(slider, 'position', 3.2, 0.12, (2.5, 0, 0), ease='out_back')
    c.shake(slider, 3.35, 0.9, amp=(0.4, 0, 0), cycles=7)
    c.tween(slider, 'position', 4.4, 0.15, (-2.5, 0, 0))
    flicker(c, shots, 3.35, 4.35, 0.08)
    c.path(ship, 3.3, 1.1, [(-4, 0, 0), (3, 0, 0), (0, 0, 0)])
    type_on(c, rows, 3.35, (0, 0, 0, 0, 0), gap=0.2)
    wave(c, rows, 4.7, step=0.06, depth=0.3)
    c.hop(tr, 5.0, dur=0.45, height=2, squash=0.12)
    return m


# -- the Tandy Color Computer -----------------------------------------------------------------------------------------
COCO = dict(green='#07E000', dark='#0A2A0A', black='#000000', yellow='#FFFF00', blue='#3B08FF', red='#CC003B',
            white='#FFFFFF', cyan='#07E399', magenta='#FF1CFF', orange='#FF8100')


def _coco_title(x, y, w, h):
    """The made-up game in the VDG's semigraphics: a moon over a crater's rim, its title."""
    ops = [R(x, y, w, h, COCO['black']), CT(x, y + 1, w, 'MOON', COCO['yellow']), C(x + 19, y + 10, 3, COCO['white']),
           C(x + 20, y + 9.5, 2.2, COCO['black'])]
    ops.append(S(x, y + h - 4, ['......##........##....', '..########..########..', '######################',
                                '######################'], {'#': COCO['orange']}))
    return ops


@card('coco')
def coco(mid):
    m = Model(mid, 'Color Computer', DESK, note='the grey TRS-80 Color Computer, its Program Pak in its side, in '
              'front of a woodgrain television; its focused clip pulls the Pak out, gives it a twirl and pushes it '
              'home, goes from Extended Color BASIC to the game, and bounces a ball on the arrows')
    case = '#9A9A98'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -5, text_screen(COCO['black'], COCO['green'], COCO['dark'],
                                                  ['EXTENDED COLOR BASIC 1.0', '(C) 1980 TANDY', '',
                                                   ('OK', COCO['dark'], True)], bh=1, cursor=COCO['dark']), wood=True)
    co = desk.part('coco', (0, 0, 12))
    co.box((-21, 0, -1), (15, 6, 11), case, name='coco_back',
           top=[VENTS(1, 1, 4, 10, 'base-1', period=2), VENTS(-5, 1, 4, 10, 'base-1', period=2),
                R(25, 8, 8, 3, '#C8C8C4'), MINI(26, 8, '16K', '#1A1A1A')],
           right=[R(2, 2, 8, 2, '#141416')])
    badge = [R(4, 0, 28, 3, '#141416'), MINI(5, 0, 'TRS-80', '#F2F2EE'), R(18, 1, 2, 1, '#D83A2E'),
             R(21, 1, 2, 1, '#3AA84A'), R(24, 1, 2, 1, '#3A6AD8'), R(1, 4, 34, 14, '#0D0B10')]
    co.box((-21, 0, 11), (15, 3.5, 29), case, name='coco_deck', top=badge)
    pal = {'k': '#A39C94', 'c': '#E8E0C8', 'r': '#D0302E', '.': '#0D0B10'}
    rows = key_rows(co, 'keys', -20, 3.5, 28, [krow(34, (8, 1, 17, 'k')),
                                                krow(34, (0, 1, 3, 'c'), (4, 9, 2, 'k'), (31, 1, 3, 'c')),
                                                krow(34, (1, 10, 2, 'k'), (31, 1, 3, 'c')),
                                                krow(34, (2, 10, 2, 'k'), (32, 1, 2, 'c')),
                                                krow(34, (0, 10, 2, 'k'), (30, 1, 2, 'r'))], pal, depth=2, pitch=3)
    pak = co.part('pak', (15, 2, 4.5))
    pak.box((11, 1.5, 2), (19, 3.5, 7), '#3A3A3E', name='pak_case',
            top=[R(1, 1, 7, 3, '#F2F0E8'), MINI(2, 1, 'MOON', '#1A1A1A')])
    title = overlay(tv, 'title', _coco_title, layer=0)
    ball = sprite(tv, 'ball', ['.#.', '###', '.#.'], {'#': COCO['cyan']}, COCO['black'], 3, 11, layer=2)

    c = m.clip('focused', 5.4)
    side_trip(c, pak, 0.1, 1.3, (4.5, 0, 0), up=10, lean=5, spin=(0, 360, 0))
    c.squash(co, 1.42, 0.1, 0.35)
    c.show(title, [(1.6, 5.0)], title.out)
    c.show(ball.show, [(1.7, 4.95)], ball.out)
    for k, t in enumerate((1.9, 2.5, 3.1, 3.7)):
        c.hop(ball, t, dur=0.55, height=6, squash=0.0)
        c.press(rows[1 + k % 2], t - 0.05, depth=0.4)
    c.path(ball, 1.9, 2.3, [(5, 0, 0), (10, 0, 0), (15, 0, 0), (19, 0, 0)])
    wave(c, rows, 4.4, step=0.06, depth=0.3, back=True)
    c.hop(co, 4.75, dur=0.45, height=2, squash=0.12)
    return m


# -- the TRS-80 Model I -----------------------------------------------------------------------------------------------
TRS_INK = '#E8F0FF'


def _trs_title(x, y, w, h):
    """The made-up game in the TRS-80's two-by-three blocks: its title, falling rocks, a ground."""
    ops = [R(x, y, w, h, '#000000'), CT(x, y + 1, w, 'METEOR', TRS_INK), H(x, y + h - 2, w, TRS_INK)]
    ops += [R(x + i, y + j, 2, 3, TRS_INK) for i, j in ((4, 9), (12, 12), (20, 8), (16, 15))]
    return ops


def _trs_stars(both):
    """The asterisks Level II BASIC shows in the top right corner while a tape loads, the second blinking."""
    def picture(x, y, w, h):
        return [R(x, y, w, h, '#000000'), T(x, y, '*', TRS_INK)] + ([T(x + 4, y, '*', TRS_INK)] if both else [])
    return picture


@card('trs-80')
def trs80(mid):
    m = Model(mid, 'TRS-80', DESK, note='a TRS-80 Model I, its Video Display behind it and a cassette recorder at its '
              'right; its focused clip types CLOAD, holds PLAY down while the reels turn and the asterisks blink in '
              'the corner, then plays the game')
    desk = m.part('desk', (0, 0, 0))
    disp = desk.part('display', (-1, 0, -8))
    rest = text_screen('#000000', '#000000', TRS_INK, ['MEMORY SIZE?', 'RADIO SHACK LEVEL II BASIC', 'READY',
                                                       ('>', TRS_INK, True)], bw=1, bh=1, cursor=TRS_INK)
    face = [R(1, 1, 32, 22, '#1F1C14'), R(1, 23, 32, 5, '#B8B8B4'), PICTURE(2, 2, 26, 20, rest),
            R(29, 3, 3, 6, '#2A2A2C'), MINI(29, 4, 'TRS', '#C8C8C4'), DOTS(3, 24, 12, 3, '#5A5A58'),
            BTN(21, 24, '#3A3A3C', 2), BTN(25, 24, '#3A3A3C', 2), BTN(29, 24, '#3A3A3C', 2)]
    disp.box((-18, 0, -8), (16, 28, -2), '#2A2A2E', name='display_front', front=face)
    disp.box((-14, 1, -20), (12, 24, -8), '#2A2A2E', name='display_back', flat=('left', 'right', 'top'),
             back=[VENTS(2, 2, 22, 19, 'base-1', period=2)])
    disp.screen = (-16, 6, 10, 26, -2)
    kb = desk.part('keyboard', (-4, 0, 14))
    kb.box((-24, 0, 4), (16, 3.5, 23), '#A3A29C', name='kb_case',
           top=[R(1, 3, 38, 15, '#2C2925'), R(13, 3, 12, 1, '#0E0C0A'), LED(29, 16, '#E8302A')])
    kb.box((-24, 3.5, 4), (16, 5, 6.5), '#A3A29C', name='kb_back',
           top=[VENTS(1, 0, 38, 2, 'base-1', period=2, vertical=True)])
    pal = {'k': '#1E1C1A', 'c': '#E6DCC6', '.': '#2C2925'}
    rows = key_rows(kb, 'keys', -23, 3.5, 21.5, [krow(38, (5, 1, 16, 'k')),
                                                  krow(38, (1, 10, 2, 'k'), (31, 3, 2, 'k')),
                                                  krow(38, (0, 9, 2, 'k'), (27, 1, 2, 'c'), (31, 3, 2, 'k')),
                                                  krow(38, (1, 9, 2, 'k'), (31, 3, 2, 'k')),
                                                  krow(38, (0, 10, 2, 'k'), (31, 3, 2, 'k'))], pal, depth=2, pitch=3)
    rec = recorder(desk, 'recorder', 24, 0, 14, colour='#3A3A3E', plate='#2C2C30', reels=True)
    cload = overlay(disp, 'cload', text_screen('#000000', '#000000', TRS_INK, ['READY', '>CLOAD'], bw=1, bh=1),
                    layer=0)
    stars = [overlay(disp, f'stars{k}', _trs_stars(k), area=(18, 1, 7, 3), layer=1 + k) for k in (0, 1)]
    title = overlay(disp, 'title', _trs_title, layer=3)
    gun = sprite(disp, 'gun', ['.#.', '###'], {'#': TRS_INK}, '#000000', 3, 16, layer=5)

    c = m.clip('focused', 5.6)
    type_on(c, rows, 0.1, (1, 2, 3, 2, 2, 2), gap=0.1)
    c.show(cload, [(0.4, 3.0)], cload.out)
    c.tween(rec.play, 'position', 0.85, 0.12, (0, -0.6, 0))
    c.squash(rec, 0.92, 0.1, 0.3)
    for reel in rec.reels:
        c.turn(reel, 1.0, 2.0, (0, -1080, 0), ease='linear')
    flicker(c, stars, 1.1, 3.0, 0.25)
    c.shake(rec, 1.0, 2.0, amp=(0.12, 0.08, 0), cycles=24)
    c.show(title, [(3.0, 5.2)], title.out)
    c.show(gun.show, [(3.05, 5.15)], gun.out)
    c.tween(rec.play, 'position', 3.1, 0.12, (0, 0.6, 0))
    c.press(rec.stop, 3.05, depth=0.5)
    c.squash(disp, 3.0, 0.06, 0.35)
    type_on(c, rows, 3.3, (0, 4, 0, 4, 0), gap=0.3)
    c.path(gun, 3.3, 1.5, [(6, 0, 0), (12, 0, 0), (18, 0, 0)])
    c.swing(rec.lid, 4.95, 0.5, (-12, 0, 0), hold=0.05)
    c.hop(rec.tape, 5.0, dur=0.35, height=0.5, squash=0.0)
    wave(c, rows, 4.9, step=0.06, depth=0.3)
    return m


# -- the SAM Coupé ----------------------------------------------------------------------------------------------------
def _sam_rest(x, y, w, h):
    return [R(x, y, w, h, '#FFFFFF'), MINI(x + 3, y + 10, 'SAM BASIC', '#000000'),
            MINI(x + 3, y + 14, '(C) 1990 MGT', '#000000')]


def _sam_boot(x, y, w, h):
    return _sam_rest(x, y, w, h) + [MINI(x + 3, y + 17, 'LOADING PEAK', '#000000', maxw=w - 4)]


def _sam_title(x, y, w, h):
    """The made-up game in the SAM's mode 4: a mountain under a sky in bands, its title."""
    ops = [BANDS(x, y, w, h, ('#2040C0', '#4060E0', '#6090F0', '#90C0F8'), (4, 4, 4, 8))]
    ops.append(S(x, y + 9, ['..........##..........', '.........####.........', '........######........',
                            '.......##....##.......', '...####......#####....', '.######......#######..',
                            '######################', '######################', '######################',
                            '######################', '######################'],
                 {'#': '#E8F0FF'}))
    ops.append(CT(x, y + 1, w, 'PEAK', '#FFFFFF'))
    return ops


@card('samcoupe')
def samcoupe(mid):
    m = Model(mid, 'SAM Coupé', DESK, note='the off-white SAM Coupé, a SAM Drive in its right bay, in front of a '
              'black television; its focused clip flips a disk out of the drive and back, boots SAM BASIC while the '
              "drive's light flickers, and skis down the game's mountain")
    case = '#E2E3DE'
    desk = m.part('desk', (0, 0, 0))
    tv = monitor(desk, -2, 0, -4, _sam_rest, case='#222326', bezel='#101012', chin=4, controls=tv_chin, name='tv')
    sam = desk.part('sam', (0, 0, 10))
    for fx in (-19, 17):
        sam.box((fx, 0, 19), (fx + 2, 0.8, 21), '#2A48A8', name='sam_foot', rim=False)
    sam.box((-22, 0.8, 10), (22, 4, 22), case, name='sam_front',
            front=[R(1, 0, 15, 3, '#C8C9C2'), R(28, 0, 15, 3, '#F4F4F2'), H(30, 1, 8, '#2E6BC8'),
                   P(40, 1, '#2E6BC8'), MINI(18, 0, 'SAM', '#1C57BB')],
            top=[T(2, 4, 'SAM', '#1C57BB'), MINI(14, 6, 'COUPE', '#1C57BB')])
    sam.box((-22, 0.8, -2), (22, 6.5, 10), case, name='sam_back',
            top=[R(1, 1, 42, 10, '#C8C9C2'), MINI(-11, 0, 'MGT', '#1C57BB')])
    pal = {'k': '#DADBD3', 'g': '#9A9C90', '.': '#C8C9C2'}
    rows = key_rows(sam, 'keys', -21, 6.5, 8.5, [krow(42, (0, 1, 3, 'g'), (5, 1, 18, 'k'), (25, 1, 3, 'g'),
                                                      (33, 3, 2, 'g')),
                                                 krow(42, (0, 1, 4, 'g'), (5, 9, 2, 'k'), (33, 3, 2, 'g')),
                                                 krow(42, (0, 11, 2, 'k'), (33, 3, 2, 'g'))], pal, depth=2, pitch=3)
    busy = parts.light(sam, 'busy', (16, 2.5, 21), (17, 3.5, 22), '#3AE060')
    disk = parts.floppy(sam, 'disk', 12, 1.8, 16, size=8, colour='#2A2C34')
    boot = overlay(tv, 'boot', _sam_boot, layer=0, colour='#FFFFFF')
    title = overlay(tv, 'title', _sam_title, layer=1)
    skier = figure(tv, 'skier', ['#.', '##', '.#'], {'#': '#E02040'}, 9, 7, layer=3)

    c = m.clip('focused', 5.6)
    c.slide(disk, 0.1, 1.3, (0, 0, 9), hold=0.5, ease_out='out_back')
    c.pop(disk, 0.45, 0.6, (0, 7, 1), spin=(0, 0, 360))
    c.squash(sam, 1.42, 0.08, 0.3)
    c.show(busy, [(1.5, 1.7), (1.8, 2.3), (2.4, 2.5), (2.6, 3.0)], busy.out)
    c.show(boot, [(1.6, 2.9)], boot.out)
    c.show(title, [(2.9, 5.2)], title.out)
    c.show(skier.show, [(3.0, 5.15)], skier.out)
    c.path(skier, 3.1, 1.9, [(3, -2, 0), (7, -3, 0), (10, -6, 0), (14, -8, 0)])
    type_on(c, rows, 3.1, (0, 1, 0, 1, 2), gap=0.35)
    c.hop(sam, 5.0, dur=0.45, height=2, squash=0.12)
    return m


# -- the Spectravideo SV-318 ------------------------------------------------------------------------------------------
def _sv_ship(u):
    e = math.sin(math.pi * u)
    return 7 * e * math.sin(6 * math.pi * u), 3 * e * (math.cos(6 * math.pi * u) - 1), 0


@card('spectravideo')
def spectravideo(mid):
    m = Model(mid, 'Spectravideo SV-318', DESK, note='the SV-318 with its built-in joystick, a cartridge in its slot, '
              'in front of a woodgrain television; its focused clip pushes the cartridge home with a click, goes from '
              'SV BASIC to the game and stirs the joystick round while a ship loops on the screen')
    case = '#EEECE6'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -2, 0, -5, text_screen(TMS['dblue'], TMS['dblue'], TMS['white'],
                                                  ['SV EXTENDED BASIC 1.1', 'COPYRIGHT 1983 (C)',
                                                   'BY MICROSOFT CORP.', ('OK', TMS['white'], True)], bw=1, bh=1,
                                                  cursor=TMS['white']), wood=True)
    sv = desk.part('sv', (0, 0, 12))
    sv.box((-20, 0, 6), (20, 3, 23), case, name='sv_deck',
           top=[R(1, 1, 28, 16, '#141416'), R(30, 2, 9, 9, '#3D3E43')])
    badge = [R(1, 1, 14, 4, '#141416'), H(2, 2, 4, '#C8302E'), H(2, 3, 4, '#F08A2A'), H(2, 4, 4, '#F2D23A'),
             MINI(7, 2, 'SV', '#F2F2EE'), R(16, 1, 7, 4, '#C8C8CC'), MINI(17, 2, '318', '#141416'),
             VENTS(30, 1, 9, 4, '#C8C6BC', period=2, vertical=True), LED(26, 2, '#C8302E')]
    sv.box((-20, 0, 0), (20, 5.5, 6), case, name='sv_back', top=badge)
    pal = {'k': '#26282C', '.': '#141416'}
    rows = key_rows(sv, 'keys', -19, 3, 22, [krow(28, (6, 1, 14, 'k')), krow(28, (1, 9, 2, 'k')),
                                              krow(28, (0, 9, 2, 'k')), krow(28, (1, 9, 2, 'k')),
                                              krow(28, (0, 5, 4, 'k'))], pal, depth=2, pitch=3)
    joy = sv.part('joystick', (14.5, 3, 12.5))
    joy.box((12.5, 3.02, 10.5), (16.5, 3.5, 14.5), '#2A2B30', name='joy_disc', rim=False,
            top=[P(1, 0, '#8A8C92'), P(0, 1, '#8A8C92'), P(3, 1, '#8A8C92'), P(1, 3, '#8A8C92')])
    joy.box((14.2, 3.5, 12.2), (14.8, 5.5, 12.8), '#C8C8CC', name='joy_stem', rim=False)
    joy.box((13.6, 5.5, 11.6), (15.4, 7.1, 13.4), '#C8302E', name='joy_ball', rim=False)
    cart = sv.part('cart', (15.5, 3, 3))
    cart.box((12, 3, 2.2), (19, 8, 3.8), '#2A2A2E', name='cart_case',
             front=[LABEL(1, 0, 5, 3, bg='#F2F0E8', art=('#4060E0', '#F0D040', '#C83A2A'))])
    title = overlay(tv, 'title', _msx_game('LOOP', '#000000', TMS['dblue']), layer=0, colour='#000000')
    ship = sprite(tv, 'ship', ['.#.', '###', '#.#'], {'#': TMS['lyellow']}, '#000000', 11, 8, layer=2)

    c = m.clip('focused', 5.4)
    c.press(cart, 0.15, depth=0.9, dur=0.25)
    c.squash(sv, 0.35, 0.08, 0.3)
    c.show(title, [(0.6, 4.9)], title.out)
    c.show(ship.show, [(0.7, 4.85)], ship.out)
    type_on(c, rows, 0.6, (0,), depth=0.4)
    c.curve(joy, 'rotation', 1.0, 3.2, circle(22, 3))
    c.curve(ship, 'position', 1.0, 3.2, _sv_ship)
    type_on(c, rows, 1.2, (1, 2, 3, 4, 1, 2, 3, 4), gap=0.35)
    c.hop(sv, 4.45, dur=0.5, height=2.5, squash=0.14)
    return m


# -- the Coleco ADAM --------------------------------------------------------------------------------------------------
ADAM_INK, ADAM_PAPER = '#0A2A6A', '#42C8C8'


def _adam_smart(x, y, w, h):
    """SmartWriter: its typewriter's screen and the SmartKeys' labels along the bottom."""
    return text_screen(ADAM_PAPER, ADAM_PAPER, ADAM_INK, ['SMARTWRITER', 'ELECTRONIC TYPEWRITER', '',
                                                          'PRESS ESCAPE/WP'], bw=1, bh=1)(x, y, w, h) + \
        [R(x + 1 + 4 * k, y + h - 3, 3, 2, '#3A3A90') for k in range(6)]


def _adam_title(x, y, w, h):
    """The made-up game: a race track's road in the TMS9918's colours, its title."""
    ops = [R(x, y, w, h, TMS['green']), R(x + 7, y, 12, h, TMS['grey']), CT(x, y + 1, w, 'APEX', TMS['white'])]
    ops += [R(x + 12, y + j, 2, 2, TMS['white']) for j in range(8, h, 4)]
    return ops


@card('adam')
def adam(mid):
    m = Model(mid, 'Coleco ADAM', DESK, note='the ADAM: its memory console, keyboard and SmartWriter printer, with a '
              'woodgrain television; its focused clip pops the data pack out of drive 1 in a flip and back, goes '
              'from SmartWriter to the game, and prints a page that rises out of the printer')
    case, light = '#D8CFC0', '#ECE5C7'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -10, 0, -8, _adam_smart, wood=True)
    # the console stands just in front of the television, so the pack comes all the way out of its drive without
    # reaching the keyboard's back row
    con = desk.part('console', (-10, 0, -0.6))
    con.box((-24, 0, -7.6), (4, 6, 7.4), case, name='console_case',
            front=[R(1, 1, 26, 2, '#3A2E2A'), MINI(2, 1, 'ADAM', '#F2F2EE'),
                   STRIPES(12, 1, 10, ['#D83A2E', '#F08A2A'], 1), R(2, 3, 9, 2, '#2A2A2E'), H(3, 4, 7, '#050506'),
                   R(14, 3, 9, 2, '#C8BFB0')],
            top=[VENTS(1, 1, 26, 3, 'base-1', period=2), R(18, 8, 8, 2, '#2A2A2E')])
    pack = con.part('pack', (-16.5, 2, 4.4))
    pack.box((-20, 1.4, -0.6), (-13, 2.8, 7), '#2C2C30', name='pack_case', rim=False,
             top=[R(1, 1, 5, 3, '#F2F0E8'), H(1, 1, 5, '#D83A2E')], flat=('left', 'right', 'back', 'bottom'))
    printer = desk.part('printer', (16, 0, 2))
    printer.box((6, 0, -6), (26, 6, 10), light, name='printer_case',
                front=[R(1, 1, 18, 2, '#3A2E2A'), MINI(2, 1, 'SMARTWRITER', '#F2F2EE', maxw=16)],
                top=[R(1, 4, 18, 3, '#1E1E20')])
    paper = printer.part('paper', (16, 6, -1))
    paper.box((10, 3, -1.6), (22, 9.5, -1.2), '#F8F6F0', name='paper_sheet', rim=False,
              front=[H(1, 1, 8, '#4A4A50'), H(1, 3, 10, '#4A4A50'), H(1, 5, 6, '#4A4A50')],
              flat=('left', 'right', 'top', 'bottom', 'back'))
    platen = printer.part('platen', (16, 6.3, -2.2))
    platen.box((8, 5.8, -3), (24, 6.8, -1.6), '#1E1E20', name='platen_roller', rim=False)
    kb = desk.part('keyboard', (-4, 0, 21))
    kb.box((-22, 0, 16), (14, 2.5, 27), light, name='kb_case', top=[R(1, 1, 34, 9, '#4A4752')])
    pal = {'k': light, 'g': '#A69C90', 's': '#4A4752', '.': '#3A3742'}
    rows = key_rows(kb, 'keys', -21, 2.5, 26, [krow(34, (8, 1, 16, 'k')),
                                                krow(34, (0, 1, 3, 'g'), (4, 9, 2, 'k'), (31, 1, 3, 'g')),
                                                krow(34, (1, 10, 2, 'k'), (32, 1, 2, 'g')),
                                                krow(34, (0, 1, 2, 'g'), (3, 6, 3, 's'), (27, 2, 2, 'g'))],
                    pal, depth=2, pitch=3)
    pad = kb.part('controller', (17.5, 0, 21.5))
    pad.box((15, 0, 17), (20, 3, 26), '#2A2A2E', name='controller_case',
            top=[R(1, 1, 3, 3, '#1A1A1C'), DOTS(1, 5, 3, 3, '#C8C8CC')])
    reading = overlay(tv, 'reading', text_screen(ADAM_PAPER, ADAM_PAPER, ADAM_INK,
                                                 ['SMARTWRITER', '', 'READING DRIVE 1...'], bw=1, bh=1), layer=0)
    title = overlay(tv, 'title', _adam_title, layer=1)
    car = sprite(tv, 'car', ['.#.', '###', '#.#'], {'#': TMS['red']}, TMS['grey'], 11, 15, layer=3)

    c = m.clip('focused', 5.8)
    # no overshoot out and straight up: any further forward and the pack would catch the keyboard's back row
    c.slide(pack, 0.1, 1.3, (0, 0, 8), hold=0.5, ease_out='out')
    c.pop(pack, 0.45, 0.6, (0, 7, 0), spin=(360, 0, 0))
    c.squash(con, 1.42, 0.08, 0.3)
    c.show(reading, [(1.5, 2.3)], reading.out)
    c.show(title, [(2.3, 5.3)], title.out)
    c.show(car.show, [(2.35, 5.25)], car.out)
    c.path(car, 2.5, 2.0, [(-3, 2, 0), (2, 5, 0), (-2, 8, 0), (0, 4, 0)])
    type_on(c, rows, 2.5, (1, 2, 1, 0, 2, 1), gap=0.3)
    c.slide(paper, 2.6, 2.4, (0, 6, 0), hold=0.8, ease_out='out')
    c.shake(printer, 2.6, 0.9, amp=(0.3, 0, 0), cycles=9)
    c.turn(platen, 2.6, 0.9, (-360, 0, 0), ease='linear')
    c.press(pad, 4.6, depth=0.4)
    wave(c, rows, 5.0, step=0.06, depth=0.3, back=True)
    return m


# -- the Atari 800 and the XE Game System -----------------------------------------------------------------------------
ATARI = dict(border='#000000', paper='#2C4C9C', ink='#9CB8F8', black='#000000', yellow='#E8C840', orange='#E87830',
             red='#D83C2C', green='#50B050', white='#F0F0F0', purple='#8050C8', sky='#1A2A60')


def _atari_title(name, sky, ground):
    def picture(x, y, w, h):
        ops = [R(x, y, w, h, sky), R(x, y + h - 4, w, 4, ground), CT(x, y + 2, w, name, ATARI['yellow'])]
        ops += [P(x + i, y + j, ATARI['white']) for i, j in ((3, 9), (21, 10), (12, 12), (7, 13))]
        return ops
    return picture


def _loop(u):
    e = math.sin(math.pi * u)
    return 8 * e * math.sin(4 * math.pi * u), 3 * e * (math.cos(4 * math.pi * u) - 1), 0


@card('atari800')
def atari800(mid):
    m = Model(mid, 'Atari 800', DESK, note='the beige Atari 800 with a CX40 joystick, in front of a woodgrain '
              'television; its focused clip lifts the lid, flips a cartridge up out of the left slot and back, shuts '
              'the lid, presses START and plays the game on the joystick')
    case, key = '#D9D0B8', '#3E3530'
    desk = m.part('desk', (0, 0, 0))
    rest = text_screen(ATARI['black'], ATARI['paper'], ATARI['ink'], ['READY'], bw=2, bh=2, cursor=ATARI['ink'])
    tv = television(desk, -4, 0, -6, rest, wood=True)
    at = desk.part('atari', (-2, 0, 11))
    at.box((-21, 0, -3), (17, 4, 26), case, name='a800_case',
           top=[R(1, 15, 30, 13, '#2A2420'), R(32, 15, 5, 13, '#C8BFA6'), VENTS(2, 1, 34, 2, 'base-1', period=2,
                                                                              vertical=True)])
    # the lid over the cartridge bay, hinged at its back: small enough to open without hiding the screen
    lid = at.part('lid', (-2, 6.5, 1))
    lid.box((-15, 4.02, 1), (11, 6.5, 9), case, name='lid_cover',
            front=[R(5, 0, 16, 3, '#CCC6B8'), MINI(7, 0, 'ATARI 800', '#965A3C')],
            top=[VENTS(2, 2, 22, 4, 'base-0.8', period=2, vertical=True)])
    cart = at.part('cart', (-9, 1, 4))
    cart.box((-13, 1, 3), (-5, 6.3, 5), '#3A3430', name='cart_case',
             front=[R(1, 1, 6, 3, '#ECE4D0'), MINI(2, 1, 'STAR', '#3E3028')])
    pal = {'k': key, '.': '#2A2420'}
    rows = key_rows(at, 'keys', -20, 4, 24.5, [krow(30, (7, 1, 14, 'k')), krow(30, (1, 9, 2, 'k')),
                                                krow(30, (0, 10, 2, 'k')), krow(30, (1, 9, 2, 'k')),
                                                krow(30, (0, 10, 2, 'k'))], pal, depth=2, pitch=3)
    fkeys = at.part('fkeys', (13.5, 4, 20))
    fkeys.box((12, 4.02, 13.5), (15, 4.6, 26), '#C8BFA6', name='fkeys_caps', rim=False,
              top=[R(0, 1 + 3 * k, 3, 2, c) for k, c in enumerate(('#BE762C', '#E29424', '#EEAC20', '#F4C028'))])
    power = parts.light(at, 'power', (13, 4, 11.5), (14, 4, 12.5), '#FF3020', face='top')
    joy = parts.joystick(desk, 'joy', 23, 0, 22, base='#1E1E20', stick_colour='#141416', button='#D03028', size=6,
                         height=6)
    title = overlay(tv, 'title', _atari_title('STAR', ATARI['sky'], ATARI['purple']), layer=0)
    ship = sprite(tv, 'ship', ['.#.', '###', '#.#'], {'#': ATARI['orange']}, ATARI['sky'], 11, 11, layer=2)

    c = m.clip('focused', 5.8)
    c.swing(lid, 0.1, 1.5, (-55, 0, 0), hold=0.8)
    c.pop(cart, 0.42, 0.8, (0, 10, 1), spin=(0, 360, 0))
    c.squash(at, 1.62, 0.1, 0.35)
    c.show(power, [(1.7, 5.6)], power.out)
    c.press(fkeys, 1.85, depth=0.4)
    c.show(title, [(2.0, 5.3)], title.out)
    c.show(ship.show, [(2.05, 5.25)], ship.out)
    c.curve(joy.stick, 'rotation', 2.3, 2.4, circle(22, 2))
    c.curve(ship, 'position', 2.3, 2.4, _loop)
    c.presses(joy.fire, (2.8, 3.3, 3.8, 4.3), depth=0.4)
    c.hop(joy, 4.75, dur=0.45, height=2.5, squash=0.15)
    wave(c, rows, 4.9, step=0.06, depth=0.3)
    return m


@card('atarixe')
def atarixe(mid):
    m = Model(mid, 'Atari XE Game System', DESK, note='the XE Game System, its keyboard in front and a beige CX40 '
              'beside it, in front of a woodgrain television; its focused clip flips the cartridge up and back into '
              'its slot, presses POWER and START and plays the game on the joystick')
    case = '#BDBBAE'
    desk = m.part('desk', (0, 0, 0))
    tv = television(desk, -6, 0, -6, _atari_title('FLARE', '#101830', '#C04838'), wood=True)
    xe = desk.part('xegs', (0, 0, 4))
    xe.box((-14, 0, -3), (14, 5, 11), case, name='xe_case', front=[R(1, 1, 26, 3, '#A8A69A'),
                                                                     MINI(2, 1, 'ATARI', '#5A5852')],
           top=[VENTS(1, 1, 10, 6, 'base-0.8', period=2), R(13, 4, 12, 3, '#2A2A2C')])
    pastel = ('#BAD6C6', '#EEE696', '#F0C0A2', '#D6CADE')
    for k, colour in enumerate(pastel[1:]):
        xe.box((-1.5 + 3.5 * (k + 1), 1.2, 11), (1 + 3.5 * (k + 1), 2.6, 11.6), colour, name=f'xe_button{k}',
               rim=False)
    start = xe.part('start', (-0.25, 1.9, 11.3))
    start.box((-1.5, 1.2, 11), (1, 2.6, 11.6), pastel[0], name='start_button', rim=False)
    powerb = xe.part('power', (11, 5, 2))
    powerb.box((9.5, 5.02, 0.5), (12.5, 5.8, 3.5), '#C6E2A8', name='power_button', rim=False)
    led = parts.light(xe, 'led', (13, 5, 5), (13.6, 5, 5.6), '#FF3020', face='top')
    cart = xe.part('cart', (5, 2, 5.5))
    cart.box((1, 2, 4.8), (9, 8, 6.2), '#343230', name='cart_case',
             front=[R(1, 1, 6, 3, '#F0EEE8'), MINI(2, 1, 'FLR', '#28282C')])
    kb = desk.part('keyboard', (0, 0, 21))
    kb.box((-18, 0, 15), (18, 2.5, 27), case, name='kb_case', top=[R(1, 1, 34, 10, '#9A988C')])
    pal = {'k': '#E8E6DC', '.': '#9A988C'}
    rows = key_rows(kb, 'keys', -17, 2.5, 26, [krow(34, (8, 1, 16, 'k')), krow(34, (2, 10, 2, 'k')),
                                                krow(34, (1, 11, 2, 'k')), krow(34, (0, 11, 2, 'k'))],
                    pal, depth=2, pitch=3)
    joy = parts.joystick(desk, 'joy', 23, 0, 14, base='#CEC8AC', stick_colour='#1A1A1C', button='#E84828', size=6,
                         height=6)
    off = overlay(tv, 'off', layer=0, colour='#000000')
    game = overlay(tv, 'game', _atari_title('GO!', '#101830', '#2A6A30'), layer=1)
    ship = sprite(tv, 'ship', ['.#.', '###', '#.#'], {'#': ATARI['yellow']}, '#101830', 11, 11, layer=3)

    c = m.clip('focused', 5.6)
    c.pop(cart, 0.1, 1.0, (0, 11, 0), spin=(0, 360, 0))
    c.squash(xe, 1.1, 0.12, 0.35)
    c.press(powerb, 1.3, depth=0.5)
    c.show(off, [(1.3, 1.6)], off.out)
    c.show(led, [(1.45, 5.4)], led.out)
    c.press(start, 1.8, depth=0.4, axis=(0, 0, -1))
    c.show(game, [(1.95, 5.2)], game.out)
    c.show(ship.show, [(2.0, 5.15)], ship.out)
    # side to side on the stick, the ship strafing with it; then the keyboard, which comes off, leaps for joy
    c.curve(joy.stick, 'rotation', 2.2, 2.4, lambda u: (0, 0, -20 * math.sin(math.pi * u) * math.sin(6 * math.pi * u)))
    c.curve(ship, 'position', 2.2, 2.4, lambda u: (8 * math.sin(math.pi * u) * math.sin(6 * math.pi * u), 0, 0))
    c.presses(joy.fire, (2.5, 2.9, 3.3, 3.7, 4.1), depth=0.4, dur=0.12)
    wave(c, rows, 4.55, step=0.06, depth=0.3)
    c.hop(kb, 4.75, dur=0.6, height=4, squash=0.18, lean=(-10, 0, 0))
    return m


# -- the Apple IIe ----------------------------------------------------------------------------------------------------
GREEN, GLASS = '#58FF78', '#08140C'


def _apple_rest(x, y, w, h):
    return [R(x, y, w, h, GLASS), MINI(x + 7, y + 1, 'APPLE //E', GREEN), T(x + 1, y + h - 6, ']', GREEN),
            R(x + 4, y + h - 6, 3, 5, GREEN)]


def _apple_title(x, y, w, h):
    """The made-up game in green: its name, a moon, a landscape of hills."""
    ops = [R(x, y, w, h, GLASS), CT(x, y + 2, w, 'ZORP', GREEN), C(x + 20, y + 10, 2, GREEN)]
    ops.append(S(x, y + h - 6, ['....##.........##.....', '..######.....######...', '.#########.##########.',
                                '######################', '#.#.#.#.#.#.#.#.#.#.#.', '.#.#.#.#.#.#.#.#.#.#.#'],
                 {'#': GREEN}))
    return ops


@card('apple2')
def apple2(mid):
    m = Model(mid, 'Apple II', DESK, note='an Apple IIe, two Disk II drives on its lid and a green-screen Monitor II '
              'on them; its focused clip opens drive 1, flips a floppy out and back, shuts it, lights IN USE while the '
              'title comes in hi-res line order, and resets with Control and RESET')
    case = '#E3DCC4'
    desk = m.part('desk', (0, 0, 0))
    ii = desk.part('apple', (0, 0, 5))
    ii.box((-17, 0, -8), (17, 6, 19), case, name='apple_case',
           top=[R(1, 15, 32, 11, '#6A6452'), MINI(2, 13, 'APPLE', '#6A6452')], front=[H(1, 1, 32, 'base-0.6')])
    pal = {'k': '#A39E8F', 'd': '#7A7466', '.': '#6A6452'}
    rows = key_rows(ii, 'keys', -16, 6, 18.5, [krow(32, (0, 1, 2, 'd'), (3, 1, 17, 'k'), (21, 1, 2, 'd'),
                                                    (24, 3, 2, 'd')),
                                               krow(32, (0, 1, 4, 'd'), (5, 8, 2, 'k'), (29, 1, 3, 'd')),
                                               krow(32, (0, 1, 3, 'd'), (4, 9, 2, 'k'), (31, 1, 1, 'd')),
                                               krow(32, (0, 1, 2, 'd'), (3, 9, 2, 'k'), (30, 1, 2, 'd'))],
                    pal, depth=2, pitch=3)
    reset = ii.part('reset', (15, 6, 6.7))
    reset.box((14, 6.02, 6.2), (16, 6.6, 7.2), '#7A7466', name='reset_key', rim=False)
    drives = []
    for k, dx in enumerate((-8.5, 8.5)):
        d = desk.part(f'drive{k}', (dx, 6, 0))
        d.box((dx - 8.2, 6, -8), (dx + 8.2, 13, 6), case, name=f'drive{k}_case',
              front=[R(1, 1, 14, 5, '#29292B'), SLOT(2, 3, 10, 1), MINI(2, 1, 'DISK II', '#C8C8C4'),
                     LED(13, 1, '#5C1614')])
        drives.append(d)
    # the door lies across the slot at rest: it turns up about its top right corner, clear of the disk, and the
    # disk comes all the way out before it flips, clear of the door standing in front of the slot and the monitor
    door = drives[0].part('door', (-6.5, 9.8, 6))
    door.box((-13.5, 9.2, 6), (-6.5, 9.8, 6.6), '#3A3A3C', name='door_lever', rim=False)
    in_use = parts.light(drives[0], 'in_use', (-4.5, 11, 0), (-3.5, 12, 6), '#FF3020')
    disk = floppy525(drives[0], 'disk', -10, 9.3, -1.5, standing=False)
    mon = monitor(desk, 0, 13, 6, _apple_rest, case=case, bezel='#C5BCA6', chin=4, d=16,
                  controls=lambda y, w: [R(w - 7, y, 4, 2, '#A89E86'), LED(w - 3, y, '#3AE060')])
    blinds = venetian(mon, 'title', _apple_title, n=3, layer=0, bg=GLASS)
    banner = overlay(mon, 'banner', _apple_rest, layer=4, colour=GLASS)
    hero = sprite(mon, 'hero', ['.#.', '###', '#.#'], {'#': GREEN}, GLASS, 4, 9, layer=5)

    c = m.clip('focused', 5.8)
    c.tween(door, 'rotation', 0.1, 0.18, (0, 0, -90))
    c.slide(disk, 0.3, 1.2, (0, 0, 14), hold=0.45, ease_out='out_back')
    c.pop(disk, 0.62, 0.55, (0, 6, 1), spin=(360, 0, 0))
    c.tween(door, 'rotation', 1.55, 0.2, (0, 0, 90), ease='out_back')
    c.squash(drives[0], 1.6, 0.1, 0.3)
    c.show(in_use, [(1.75, 3.2)], in_use.out)
    holds(c, [(b, 1.9 + 0.35 * k) for k, b in enumerate(blinds)], 4.75)
    c.show(hero.show, [(3.0, 4.7)], hero.out)
    c.path(hero, 3.05, 1.5, [(5, 0, 0), (10, 2, 0), (15, 0, 0)])
    type_on(c, rows, 3.1, (1, 0, 1, 0), gap=0.3)
    type_on(c, rows, 4.6, (2, 3), gap=0.08, depth=0.4)
    c.press(reset, 4.66, depth=0.4)
    c.show(banner, [(4.75, 5.05)], banner.out)
    c.wiggle(mon, 4.8, 0.6, amp=(0, 0, 3), cycles=2)
    c.squash(drives[1], 5.2, 0.06, 0.3)
    return m
