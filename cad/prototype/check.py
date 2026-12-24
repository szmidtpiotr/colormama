"""Check the prototype parts: 2D clearances, watertight STL, assembly collisions."""
import math
import sys
from itertools import combinations

import trimesh
from shapely import Point, box

import frames as f

GASKET = 0.6


def module(point, angle, diameter):
    """PCB, LED, solder legs and the two passives, PCB back face at Z = POCKET - 1.2."""
    z = f.POCKET - 1.2
    t = trimesh.transformations
    parts = [trimesh.creation.cylinder(diameter / 2, 1.2, transform=t.translation_matrix([0, 0, z + .6]))]
    for w, h, d, x, y in [(5, 5, 1.6, 0, 0), (4.2, 7.2, .5, 0, 0), (1, 2.6, .6, 0, 3.75), (1, 2.6, .6, 0, -3.75)]:
        size = (w, h, d) if x == 0 and y == 0 and h != 7.2 else (h, w, d) if h == 7.2 else (h, w, d)
        parts.append(trimesh.creation.box(size, transform=t.translation_matrix([x, y, z + 1.2 + d / 2])))
    m = trimesh.boolean.union(parts, engine='manifold')
    m.apply_transform(t.rotation_matrix(math.radians(angle), [0, 0, 1]))
    m.apply_translation([*point, 0])
    return m


def header(place, size=f.HEADER):
    """3-pin header in cap coordinates: housing below the floor, tails 3.4 mm into the wiring space."""
    t = trimesh.transformations
    parts = [trimesh.creation.box((*size, 7), transform=t.translation_matrix([0, 0, f.CAP_PLATE - 3.5]))]
    parts += [trimesh.creation.box((.64, .64, 3.4), transform=t.translation_matrix([x, 0, f.CAP_PLATE + 1.7])) for x in (-2.5, 0, 2.5)]
    m = trimesh.boolean.union(parts, engine='manifold')
    m.apply_transform(t.rotation_matrix(math.radians(place[2]), [0, 0, 1]))
    m.apply_translation([*place[:2], 0])
    return m


def volume(a, b):
    m = trimesh.boolean.intersection([a, b], engine='manifold')
    return 0 if m.is_empty else abs(m.volume)


for name in sys.argv[1:] or ['O2', 'A7']:
    l = f.read_letters()[name]
    r = f.layout(l)
    pts = l['leds']
    wall = min(math.dist(a, b) for a, b in combinations(pts, 2)) - f.SOCKET - 2 * f.MOUTH
    edge = min(r['cavity'].boundary.distance(Point(p)) for p in pts) - f.SOCKET / 2
    led = [f.placed(box(-2.5, -2.5, 2.5, 2.5), p, a) for p, a in zip(pts, r['angles'])]
    assert wall > .9 and edge > .5, (wall, edge)
    assert all(r['channel'].contains(g) for g in led), 'LED covered by the frame'
    assert len(r['ribs']) == sum(4 if i.area > 1000 else 3 for i in l['islands'])
    open_back = r['pockets'].union(r['grooves'])
    links = f.wires(pts, r['angles'])
    for i, (p, a) in enumerate(zip(pts, r['angles']), 1):
        for net, row, g in f.pads(p, a):
            assert r['pockets'].contains(g.buffer(.4)), (name, 'pad covered', i, net, row)
    for i, w in enumerate(links, 1):
        if math.dist(pts[i - 1], pts[i]) > 16:
            continue                              # loose wires between strokes may cross, they are insulated
        assert not any(a.crosses(b) for a, b in combinations(w.values(), 2)), (name, 'wires cross', i)
    over = [i for i, w in enumerate(links, 1) if not all(open_back.buffer(.01).contains(q.buffer(.65)) for q in w.values())]
    span = [q.length for w in links for q in w.values()]
    lens = r['stroke'].buffer(f.SEAT - f.SEAT_GAP)
    assert r['stroke'].buffer(f.SEAT).contains(lens)
    parts = {k: trimesh.load(f.ROOT / 'stl' / f'{name}-{k}.stl') for k in ('Ramka', 'Pokrywa', 'Atrapa', 'Mleczna')}
    for k, m in parts.items():
        assert m.is_watertight and m.volume > 0 and m.body_count == 1, (name, k, m.is_watertight, m.body_count)
    top = f.CAP_PLATE + f.CAP_SPACE
    parts['Pokrywa'].apply_translation([0, 0, -top])
    parts['Atrapa'].apply_translation([0, 0, f.FRAME_H + GASKET])
    parts['Mleczna'].apply_translation([0, 0, f.FRAME_H + GASKET + f.BOARD - f.RESIN])
    for a, b in combinations(parts, 2):
        v = volume(parts[a], parts[b])
        assert v < .5, (name, a, b, v)
    hold = []
    for p, a in zip(pts, r['angles']):
        for d in (9.12, 9.5):
            m = module(p, a, d)
            v = volume(parts['Ramka'], m)
            assert v < .05, (name, 'module hits frame', p, d, v)
            m.apply_translation([0, 0, .3])       # pushed towards the board it must be stopped
            hold.append(volume(parts['Ramka'], m))
    assert min(hold) > .1, (name, 'module not held', min(hold))
    skin = 3 * .64 ** 2 * f.PLUG_SKIN             # the tails only pierce the thin skin
    assert len(r['plug']['places']) == (2 if name in f.OUTPUTS else 1)
    for place, room in zip(r['plug']['places'], r['plug']['room']):
        plug = header(place)
        plug.apply_translation([0, 0, -top])
        assert volume(parts['Pokrywa'], plug) < skin + .02, (name, 'connector does not fit the cap')
        big = header(place, (f.PLUG[0] + .2, f.PLUG[1] + .2))
        big.apply_translation([0, 0, -top])
        assert volume(parts['Pokrywa'], big) > 1, (name, 'seat does not hold the connector')
        tails = -plug.bounds[1][2]
        assert tails > 1.5 and volume(parts['Ramka'], plug) == 0, (name, 'connector tails', tails)
        print('OK', name, f'connector: tails {tails:.1f} mm from the frame, {room:.1f} mm beside the nearest pad')
    print('OK', name, f'socket wall {wall:.2f}, cap wall gap {edge:.2f}, ribs {len(r["ribs"])}, tab contact {min(hold) / .3:.2f} mm2')
    print('   ', name, f'wire pad to pad {min(span):.1f}-{max(span):.1f} mm, links not fully inside the grooves: {over}')
