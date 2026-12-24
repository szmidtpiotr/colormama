"""Export the prototype set as editable Partdown files for the 3D Builds viewer.

Uses the same constants and layout as frames.py, so both describe one geometry.
Run: python3 partdown.py OUTPUT_DIR            O and A bench set with a board dummy
     python3 partdown.py OUTPUT_DIR --board    whole sign: letters cut through a real board
"""
import sys
from pathlib import Path

import ezdxf

import frames as f

LABELS = {'O2': ('o', 'O'), 'A7': ('a', 'A')}
BOARD_SIZE = (1000, 335)   # shortened oak board, live edge on both long sides
SPACING = 110        # A stands this far to the right of O
PCB_D, PCB_T = 9.5, 1.2
PLACE = 'frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])'
SCREW = '3.4'
BED = '  // Tył na stole, bez podpór\n  frame print_bed = place({}.bottom, at: [0, 0])'


def n(v):
    return f'{v:.3f}'.rstrip('0').rstrip('.') if abs(v) >= .0005 else '0'


def points(pts):
    return '[' + ', '.join(f'[{n(x)}, {n(y)}]' for x, y in pts) + ']'


def length(name, value, low, high, label):
    return f'  param {name}: length = {n(value)} in {n(low)}..{n(high)} "{label}"'


def write_dxf(path, l, r):
    doc = ezdxf.new('R2010')
    doc.units = ezdxf.units.MM
    space = doc.modelspace()

    def add(layer, region):
        if layer not in doc.layers:
            doc.layers.add(layer)
        for p in f.polygons(region):
            for ring in (p.exterior, *p.interiors):
                space.add_lwpolyline(list(ring.coords)[:-1], close=True, dxfattribs={'layer': layer})
    add('SHELL', l['shell'])
    add('OUTER', l['outer'])
    add('STROKE', r['stroke'])
    add('ARROWS', r['arrows'])
    add('MARKS', r['plug']['marks'])
    for rib in r['ribs']:
        add('RIBS', rib)
    doc.saveas(path)


def head(title, color, material='PLA'):
    return ['partdown 2', f'part "{title}" {{', f'  material "{material}"', f'  color "{color}"',
            '  made by print(walls: 3, infill: 20, supports: false)', '  or made by print(walls: 3, infill: 20, supports: false), material "PETG"', '']


def frame(key, title, l, r):
    leds = l['leds']
    links = [(a, b) for a, b in zip(leds, leds[1:]) if f.math.dist(a, b) < 16]
    out = head(f'Ramka {title}', '#aab4bd')
    out += [length('socket', f.SOCKET, 9.3, 11, 'Średnica gniazda na płytkę'),
            length('pocket', f.POCKET, 1.6, 4, 'Głębokość gniazda'),
            length('tab_h', f.TAB_H, .4, 1.6, 'Grubość zaczepów pod płytką'),
            length('wall_h', f.WALL_H, 3, 15, 'Wysokość kanału światła'),
            length('channel', f.CHANNEL, 0, 1.5, 'Poszerzenie kanału światła'),
            length('groove_w', f.GROOVE_W, 4, 8, 'Szerokość kanalika na przewody'),
            length('groove_h', f.GROOVE_H, .4, 2, 'Głębokość kanalika na przewody'), '',
            f'  let leds = {points(leds)}',
            '  let height = pocket + tab_h + wall_h', '',
            '  // Płaska podstawa w kształcie litery z uszami na śruby',
            f'  sketch body_plan on xy {{ outline = import("{key}.dxf", layer: "SHELL") }}',
            '  body = extrude(body_plan, height)',
            '  // Kanał, którym światło idzie do wycięcia w desce',
            '  sketch light_plan on xy(height) {',
            f'    letter = import("{key}.dxf", layer: "STROKE")',
            '    outline = offset(letter, channel)', '  }',
            '  light_channel = cut(light_plan, depth: wall_h)',
            '  // Gniazda na płytki, otwarte od tyłu',
            '  sketch socket_plan on xy(pocket) { sockets = repeat(circle(d: socket), at: leds) }',
            '  sockets = cut(socket_plan, depth: pocket)',
            '  // Wlot trochę szerszy, żeby płytka wchodziła prosto',
            f'  sketch mouth_plan on xy({n(f.MOUTH_H)}) {{ mouths = repeat(circle(d: socket + {n(2 * f.MOUTH)}), at: leds) }}',
            f'  mouths = cut(mouth_plan, depth: {n(f.MOUTH_H)})',
            '  // Okna na diody; zostają po cztery zaczepy trzymające brzeg płytki',
            '  let tab = formula(a, is: turn(rect(socket / 2 + 0.3 - '
            f'{n(f.TAB_IN)}, {n(f.TAB_W)}, center: [(socket / 2 + 0.3 + {n(f.TAB_IN)}) / 2, 0]), a * 1 deg))',
            '  let window = formula(a, is: circle(d: socket) - tab(a) - tab(a + 90) - tab(a + 180) - tab(a + 270))',
            '  sketch window_plan on xy(pocket + tab_h) {']
    out += [f'    w{i} = move(window({n(a + 45)}), by: leds[{i}])' for i, a in enumerate(r['angles'])]
    out += ['  }', '  windows = cut(window_plan, depth: tab_h)',
            '  // Kanaliki na trzy przewody między sąsiednimi gniazdami',
            '  sketch groove_plan on xy(groove_h) {']
    out += [f'    g{i} = stroke({points(link)}, width: groove_w)' for i, link in enumerate(links)]
    out += ['  }', '  wire_grooves = cut(groove_plan, depth: groove_h)',
            '  // Strzałki od IN do OUT; kropka przy pierwszej diodzie',
            f'  sketch arrow_plan on xy({n(f.ARROW_H)}) {{ arrows = import("{key}.dxf", layer: "ARROWS") }}',
            f'  arrows = cut(arrow_plan, depth: {n(f.ARROW_H)})',
            '  // Otwory na śruby M3', mounts(l), '', BED.format('body'), '  ' + PLACE, '}']
    return out


def mounts(l):
    pts = points([(x, y) for x, y, _ in l['mounts']])
    return (f'  sketch screw_plan on xy {{ holes = repeat(circle(d: {SCREW}), at: {pts}) }}\n'
            '  screw_holes = cut(screw_plan)')


def turned(r, w, h):
    x, y, a = r['plug']['place']
    return f'move(turn(rect({w}, {h}), {n(a)} deg), by: [{n(x)}, {n(y)}])'


def header(key, title, l, r):
    """Bought 3-pin XH header in the cap, in cap coordinates."""
    out = ['partdown 2', f'part "Złącze {title}" {{', '  material "PA66" (density: 1140 kg/m3)', '  color "#f4f1e4"', '  bought',
           '  designation "XH 3-pin, część #411"', '', length('plate', f.CAP_PLATE, 1.2, 4, 'Grubość pokrywy'), '',
           '  // rough: obrys jak JST XH, potwierdzony próbnikiem, wysokość i piny z karty JST XH',
           f'  sketch shell_plan on xy(plate) {{ outline = {turned(r, *map(n, f.HEADER))} }}',
           '  body = extrude(shell_plan, 7, down: true)',
           f'  sketch hollow_plan on xy(plate - 1.3) {{ hollow = {turned(r, n(f.HEADER[0] - 1.6), n(f.HEADER[1] - 1.6))} }}',
           '  hollow = cut(hollow_plan, depth: 5.7)']
    x, y, a = r['plug']['place']
    pins = [f.placed(f.Point(d, 0), (x, y), a) for d in (-2.5, 0, 2.5)]
    out += ['  sketch pin_plan on xy(plate - 1.3) {']
    out += [f'    p{i} = move(turn(rect(0.64, 0.64), {n(a)} deg), by: [{n(q.x)}, {n(q.y)}])' for i, q in enumerate(pins)]
    out += ['  }', '  pins = extrude(pin_plan, 4.7, down: true)',
            '  // Końce do lutowania; na wysokości błonki 0,2 mm, którą się wycina, pinów nie pokazano',
            f'  sketch tail_plan on xy(plate + {n(f.PLUG_SKIN)}) {{']
    out += [f'    t{i} = move(turn(rect(0.64, 0.64), {n(a)} deg), by: [{n(q.x)}, {n(q.y)}])' for i, q in enumerate(pins)]
    out += ['  }', f'  tails = extrude(tail_plan, {n(3.4 - f.PLUG_SKIN)})']
    return out + ['', '  ' + PLACE, '}']


def cap(key, title, l, r):
    out = head(f'Pokrywa {title}', '#7f8d99')
    out += [length('plate', f.CAP_PLATE, 1.2, 4, 'Grubość pokrywy'),
            length('space', f.CAP_SPACE, 3, 15, 'Miejsce na przewody'),
            length('wall', f.CAP_WALL, 1.2, 3, 'Grubość ścianki'),
            length('cable', f.CABLE, 3, 10, 'Otwór na kabel'),
            length('plug_w', f.PLUG[0], 9, 12, 'Gniazdo złącza, długość'),
            length('plug_h', f.PLUG[1], 5, 8, 'Gniazdo złącza, szerokość'), '',
            '  // Płyta z tyłu litery',
            f'  sketch body_plan on xy {{ outline = import("{key}.dxf", layer: "SHELL") }}',
            '  body = extrude(body_plan, plate + space)',
            '  // Wnętrze na przewody, z pełnym materiałem wokół śrub',
            '  sketch space_plan on xy(plate + space) {',
            f'    letter = import("{key}.dxf", layer: "OUTER")',
            f'    posts = repeat(circle(d: 13), at: {points([(x, y) for x, y, _ in l["mounts"]])})',
            f'    outline = offset(letter, {n(f.RIM)} - wall) - posts', '  }',
            '  wire_space = cut(space_plan, depth: space)',
            '  // Wyjście kabla',
            f'  sketch cable_plan on xy {{ hole = circle(d: cable, center: [{n(r["spot"].x)}, {n(r["spot"].y)}]) }}',
            '  cable_hole = cut(cable_plan)',
            '  // Gniazdo na złącze XH 3-pin, otwarte od tyłu; cienka błonka nad otworem do wycięcia nożykiem',
            '  sketch plug_boss_plan on xy(plate) {',
            f'    boss = {turned(r, "plug_w + " + n(2 * f.PLUG_WALL), "plug_h + " + n(2 * f.PLUG_WALL))}', '  }',
            f'  plug_boss = extrude(plug_boss_plan, {n(f.PLUG_FLOOR)})',
            f'  sketch plug_plan on xy(plate) {{ seat = {turned(r, "plug_w", "plug_h")} }}',
            '  plug_seat = cut(plug_plan, depth: plate)',
            f'  sketch pin_plan on xy(plate + {n(f.PLUG_FLOOR)}) {{ slot = {turned(r, *map(n, f.PLUG_PINS))} }}',
            f'  pin_slot = cut(pin_plan, depth: {n(f.PLUG_FLOOR - f.PLUG_SKIN)})',
            '  // Plus przy pinie 5 V, kreska po stronie wycięć w złączu',
            f'  sketch mark_plan on xy({n(f.PLUG_MARK)}) {{ marks = import("{key}.dxf", layer: "MARKS") }}',
            f'  marks = cut(mark_plan, depth: {n(f.PLUG_MARK)})',
            '  // Otwory na śruby M3', mounts(l), '', BED.format('body'), '  ' + PLACE, '}']
    return out


def dummy(key, title, l, r):
    out = head(f'Atrapa deski {title}', '#c79a63')
    out += [length('board', f.BOARD, 15, 40, 'Grubość deski'),
            length('resin', f.RESIN, 1, 5, 'Grubość warstwy mlecznej'), '',
            '  // Uszy na śruby',
            f'  sketch ear_plan on xy {{ outline = import("{key}.dxf", layer: "SHELL") }}',
            f'  ears = extrude(ear_plan, {n(f.DUMMY_EAR)})',
            '  // Fragment deski wokół litery',
            '  sketch body_plan on xy {', f'    letter = import("{key}.dxf", layer: "OUTER")',
            f'    outline = offset(letter, {n(f.RIM)})', '  }',
            '  body = extrude(body_plan, board)',
            '  // Wycięta litera',
            f'  sketch letter_plan on xy {{ letter = import("{key}.dxf", layer: "STROKE") }}',
            '  letter = cut(letter_plan)',
            '  // Mostki trzymające środek litery, tylko w atrapie',
            f'  sketch rib_plan on xy {{ ribs = import("{key}.dxf", layer: "RIBS") }}',
            f'  ribs = extrude(rib_plan, {n(f.RIB_H)})',
            '  // Gniazdo na płytkę mleczną',
            '  sketch seat_plan on xy(board) {', f'    edge = import("{key}.dxf", layer: "STROKE")',
            f'    outline = offset(edge, {n(f.SEAT)})', '  }',
            '  diffuser_seat = cut(seat_plan, depth: resin)',
            '  // Otwory na śruby M3', mounts(l), '', BED.format('body'), '  ' + PLACE, '}']
    return out


def diffuser(key, title, l, r):
    out = head(f'Płytka mleczna {title}', '#f4f1e8')
    out += [length('resin', f.RESIN, 1, 5, 'Grubość warstwy mlecznej'), '',
            '  // Zastępuje żywicę w próbie',
            '  sketch plan on xy {', f'    letter = import("{key}.dxf", layer: "STROKE")',
            f'    outline = offset(letter, {n(f.SEAT - f.SEAT_GAP)})', '  }',
            '  plate = extrude(plan, resin)', '', BED.format('plate'), '  ' + PLACE, '}']
    return out


def leds(key, title, l, r):
    out = ['partdown 2', f'part "Diody {title}" {{', '  material "FR4" (density: 1850 kg/m3)', '  color "#f2f2ee"', '  bought',
           '  designation "WS2812B 5 V, 9,5 mm"', '',
           length('pocket', f.POCKET, 1.6, 4, 'Głębokość gniazda'),
           f'  let leds = {points(l["leds"])}', '',
           '  // rough: grubość płytki przyjęta 1,2 mm, bez pomiaru',
           f'  sketch board_plan on xy(pocket - {n(PCB_T)}) {{ boards = repeat(circle(d: {n(PCB_D)}), at: leds) }}',
           f'  boards = extrude(board_plan, {n(PCB_T)})',
           '  // Dioda 5 x 5 mm, świeci do przodu', '  sketch chip_plan on xy(pocket) {']
    out += [f'    c{i} = move(turn(rect(5, 5), {n(a)} deg), by: leds[{i}])' for i, a in enumerate(r['angles'])]
    out += ['  }', '  chips = extrude(chip_plan, 1.6)',
            '  // rough: położenie pól lutowniczych odczytane ze zdjęcia płytki']
    for net, name, color in (('-', 'gnd', '#30343a'), ('D', 'data', '#2f9e5b'), ('+', 'vcc', '#d0453b')):
        out.append(f'  sketch {name}_plan on xy(pocket - {n(PCB_T)}) {{')
        k = 0
        for p, a in zip(l['leds'], r['angles']):
            for kind, _, g in f.pads(p, a):
                if kind == net:
                    out.append(f'    p{k} = move(turn(rect({n(f.PAD_L)}, {n(f.PAD_W)}), {n(a)} deg), by: [{n(g.centroid.x)}, {n(g.centroid.y)}])')
                    k += 1
        out += ['  }', f'  {name}_pads = extrude({name}_plan, 0.06, down: true)', f'  color {name}_pads.end "{color}"']
    return out + ['', '  ' + PLACE, '}']


def wavy_edge(x0, x1, y, phase):
    steps = 14
    return [(x0 + (x1 - x0) * i / steps, y + 3 * f.math.sin(i * 1.7 + phase) + 2 * f.math.sin(i * .6 + 2 * phase))
            for i in range(steps + 1)]


def sign_board(centre):
    cx, cy = centre
    w, h = BOARD_SIZE
    low = wavy_edge(cx - w / 2, cx + w / 2, cy - h / 2, .4)
    high = wavy_edge(cx + w / 2, cx - w / 2, cy + h / 2, 1.9)
    return ['partdown 2', 'part "Deska" {', '  material "Oak" (density: 700 kg/m3)', '  color "#b98a55"', '  made by cnc_router',
            '', length('board', f.BOARD, 15, 40, 'Grubość deski'), '',
            '  // rough: linia oflisu jest umowna, deski nikt jeszcze nie zmierzył',
            '  sketch board_plan on xy {',
            f'    outline = path([{n(low[0][0])}, {n(low[0][1])}], spline({points(low[1:])}), line([{n(high[0][0])}, {n(high[0][1])}]), spline({points(high[1:])}))',
            '  }', '  body = extrude(board_plan, board)',
            '  // Litery frezowane na wylot; środki O, R i A zostają jako osobne kawałki',
            '  sketch letter_plan on xy { letters = import("sign.dxf", layer: "STROKE") }',
            '  letters = cut(letter_plan)', '', '  ' + PLACE, '}']


def sign_resin():
    return ['partdown 2', 'part "Żywica z białym pigmentem" {', '  material "Epoxy" (density: 1150 kg/m3)', '  color "#f6f3ea"',
            '  made by cast', '', length('resin', f.RESIN, 1.5, 5, 'Grubość żywicy'), '',
            '  // Wypełnia wycięte litery równo z frontem deski',
            '  sketch plan on xy { letters = import("sign.dxf", layer: "STROKE") }',
            '  layer = extrude(plan, resin)', '', '  ' + PLACE, '}']


def sign_assembly(keys):
    out = ['partdown 2', 'assembly "Szyld COLORMAMA w desce" {',
           length('board', f.BOARD, 15, 40, 'Grubość deski'),
           length('resin', f.RESIN, 1.5, 5, 'Grubość żywicy'),
           length('socket', f.SOCKET, 9.3, 11, 'Średnica gniazda na płytkę'),
           length('pocket', f.POCKET, 1.6, 4, 'Głębokość gniazda'),
           length('tab_h', f.TAB_H, .4, 1.6, 'Grubość zaczepów pod płytką'),
           length('wall_h', f.WALL_H, 3, 15, 'Wysokość kanału światła'),
           length('space', f.CAP_SPACE, 3, 15, 'Miejsce na przewody'),
           length('gasket', .6, 0, 2, 'Grubość pianki'), '',
           f'  let plate = {n(f.CAP_PLATE)}', '  let front = pocket + tab_h + wall_h + gasket', '']

    def put(body, args, x, y, z):
        return [f'  use {body} = part("{body}.part", {args})',
                f'  frame {body}_place = place(origin: [{n(x)}, {n(y)}, {z}], z: [0, 0, 1], x: [1, 0, 0])',
                f'  joint {body}_joint = fixed({body}_place, {body}.seat, same_way: true)']
    out += put('deska', 'board: board', 0, 0, 'front') + put('zywica', 'resin: resin', 0, 0, 'front + board - resin')
    for key, x, y in keys:
        out += put(f'{key}_ramka', 'socket: socket, pocket: pocket, tab_h: tab_h, wall_h: wall_h', x, y, '0')
        out += put(f'{key}_diody', 'pocket: pocket', x, y, '0')
        out += put(f'{key}_pokrywa', 'plate: plate, space: space', x, y, '-(plate + space)')
        out += put(f'{key}_zlacze', 'plate: plate', x, y, '-(plate + space)')
    return out + ['}']


def write(path, lines):
    path.write_text('\n'.join(lines) + '\n')


def export_sign(target):
    letters = f.read_letters()
    keys, strokes = [], []
    for name, l in letters.items():
        key, title = name.lower(), f'{name[0]} ({name[1]})'
        r = f.layout(l)
        write_dxf(target / f'{key}.dxf.txt', l, r)
        for part, make in dict(ramka=frame, pokrywa=cap, zlacze=header, diody=leds).items():
            write(target / f'{key}_{part}.part.txt', make(key, title, l, r))
        keys.append((key, *l['origin']))
        strokes.append(f.translate(r['stroke'], *l['origin']))
    text = f.unary_union(strokes)
    x0, y0, x1, y1 = text.bounds
    doc = ezdxf.new('R2010')
    doc.units = ezdxf.units.MM
    for p in f.polygons(text):
        for ring in (p.exterior, *p.interiors):
            doc.modelspace().add_lwpolyline(list(ring.coords)[:-1], close=True, dxfattribs={'layer': 'STROKE'})
    doc.saveas(target / 'sign.dxf.txt')
    write(target / 'deska.part.txt', sign_board(((x0 + x1) / 2, (y0 + y1) / 2)))
    write(target / 'zywica.part.txt', sign_resin())
    write(target / 'main.asm.txt', sign_assembly(keys))
    print('OK sign', [round(v, 1) for v in text.bounds], len(f.polygons(text)), 'letters', target)


def assembly():
    out = ['partdown 2', 'assembly "Ramki LED: O i A" {',
           length('apart', 0, 0, 60, 'Rozsunięcie części (0 = złożone)'),
           length('socket', f.SOCKET, 9.3, 11, 'Średnica gniazda na płytkę'),
           length('pocket', f.POCKET, 1.6, 4, 'Głębokość gniazda'),
           length('tab_h', f.TAB_H, .4, 1.6, 'Grubość zaczepów pod płytką'),
           length('wall_h', f.WALL_H, 3, 15, 'Wysokość kanału światła'),
           length('space', f.CAP_SPACE, 3, 15, 'Miejsce na przewody'),
           length('board', f.BOARD, 15, 40, 'Grubość deski'),
           length('resin', f.RESIN, 1, 5, 'Grubość warstwy mlecznej'),
           length('gasket', .6, 0, 2, 'Grubość pianki'), '',
           f'  let plate = {n(f.CAP_PLATE)}', '  let front = pocket + tab_h + wall_h + gasket', '']
    z = {'ramka': '0', 'diody': '0', 'pokrywa': '-(plate + space) - apart', 'zlacze': '-(plate + space) - apart', 'atrapa': 'front + apart',
         'mleczna': 'front + board - resin + 2 * apart'}
    args = {'ramka': 'socket: socket, pocket: pocket, tab_h: tab_h, wall_h: wall_h', 'diody': 'pocket: pocket',
            'pokrywa': 'plate: plate, space: space', 'zlacze': 'plate: plate', 'atrapa': 'board: board, resin: resin', 'mleczna': 'resin: resin'}
    for key, x in (('o', 0), ('a', SPACING)):
        for part in z:
            b = f'{key}_{part}'
            out += [f'  use {b} = part("{b}.part", {args[part]})',
                    f'  frame {b}_place = place(origin: [{x}, 0, {z[part]}], z: [0, 0, 1], x: [1, 0, 0])',
                    f'  joint {b}_joint = fixed({b}_place, {b}.seat, same_way: true)']
        out.append('')
    return out + ['}']


if __name__ == '__main__':
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    if '--board' in sys.argv:
        export_sign(target)
        sys.exit()
    letters = f.read_letters()
    makers = dict(ramka=frame, pokrywa=cap, atrapa=dummy, mleczna=diffuser, diody=leds, zlacze=header)
    for name, (key, title) in LABELS.items():
        l = letters[name]
        r = f.layout(l)
        write_dxf(target / f'{key}.dxf.txt', l, r)
        for part, make in makers.items():
            (target / f'{key}_{part}.part.txt').write_text('\n'.join(make(key, title, l, r)) + '\n')
    (target / 'main.asm.txt').write_text('\n'.join(assembly()) + '\n')
    print('OK', target)
