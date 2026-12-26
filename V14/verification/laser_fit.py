"""Fit of the V14 laser nose, module, panel and switch in the exported geometry. Lengths in mm."""
from itertools import combinations
from pathlib import Path
import manifold3d as m
import numpy as np
assert __debug__
root = Path(__file__).parent
M = m.Manifold


def solid(t):
    p, i = np.unique(t.reshape(-1, 3), axis=0, return_inverse=True)
    s = M(m.Mesh(p, i.reshape(-1, 3).astype('uint32')))
    assert str(s.status()) == 'No error'
    return s


def rod(r, a, b, x=0):
    return M.cylinder(b-a, r, r, 80).rotate([-90, 0, 0]).translate([x, a, 101])


def clear(a, b, what=''):
    v = abs((a ^ b).volume())
    assert v < .001, (what, v)


d = {k: solid(v) for k, v in np.load(root/'assembly.npz').items()}
h = {k: solid(v) for k, v in np.load(root/'handset.npz').items()}
nose, laser, head = d['laser_nose'], d['hw_laser'], d['head']
for k, s in d.items():
    if k != 'laser_nose': clear(nose, s, k)
    if k != 'hw_laser': clear(laser, s, k)
for a, b in combinations(h, 2):
    clear(h[a], h[b], (a, b))
print('PASS static fit,', len(d), 'turret and', len(h), 'handset solids')
clear(rod(3.55, 172, 193), nose)
assert (rod(3.7, 173, 193) ^ nose).volume() > 40
assert (rod(3.4, 193.4, 195) ^ nose).volume() > 20 and (rod(3.45, 170.6, 172) ^ head).volume() > 4
clear(rod(2.45, 193, 260), nose)
print('PASS module bore, front lip and head face hold a 7.0 x 21 module. Beam opening 5.0')
for x in (-6.3, 6.3):
    clear(rod(2, 174.4, 176.5, x), nose); clear(rod(1.55, 174.4, 260, x), nose)
    clear(rod(.83, 168.4, 172, x), head)
    assert (rod(1, 168.4, 172, x) ^ head).volume() > 2
    clear(rod(1, 160, 178.4, x) - rod(1, 160, 166, x) - head, laser)
print('PASS 2 x M2x6, 3.6 bite, 4.0 head and 3.1 driver shaft')
for x in (-1.27, 1.27):
    wire = rod(.95, -70, 172, x)
    for k, s in d.items():
        if k not in ('hw_laser',): clear(wire, s, k)
print('PASS two 1.9 insulated wires through the barrel and rear cover')
tilt = [k for k in d if k in ('head', 'head_back', 'camera_carrier', 'hw_webcam')]
rest = M.batch_boolean([s for k, s in d.items() if k not in tilt+['laser_nose', 'hw_laser']], m.OpType.Add)
for a in np.arange(-20, 30.5, .5):
    moved = (nose + laser).translate([0, 0, -108]).rotate([float(a), 0, 0]).translate([0, 0, 108])
    clear(moved, rest, a)
print('PASS 101 tilt positions from -20 to +30')
panel = h['Panel']
clear(M.cylinder(5, 3.1, 3.1, 64).translate([3, -8, 33]), panel)
ring = (M.cylinder(3, 6, 6, 64) - M.cylinder(3, 3.25, 3.25, 64)).translate([3, -8, 34])
assert abs((ring ^ panel).volume()/ring.volume()-1) < .01
print('PASS switch hole and full washer seat')
for f in ('laser_nose', 'Panel'):
    t = np.fromfile(root.parent/'stl'/(f+'.stl'), offset=84, dtype='3f4,(3,3)f4,u2')['f1']
    s = solid(t)
    assert len(s.decompose()) == 1 and abs(t[..., 2].min()) < 1e-4
    print('PASS', f, 'closed single solid', np.ptp(t, axis=(0, 1)).round(1), round(s.volume()/1000, 2), 'cm3')
