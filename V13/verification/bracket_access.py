"""Check actual exported meshes, before wiring or fitting the upper assembly."""
from pathlib import Path
from math import degrees, atan2
import numpy as np
import manifold3d as m

M = m.Manifold
if not __debug__:
    raise RuntimeError('Enable assertions')


def part(tri):
    p, i = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    b = M(m.Mesh(p, i.reshape(-1, 3).astype('uint32')))
    assert str(b.status()) == 'No error'
    return b


def sweep(x, r, bottom):
    # Hull both adjustment limits, sweeping vertically to above the deck.
    return M.batch_hull([M.cylinder(55, r, r, 96).translate([x, y, bottom])
                         for y in (-83, -80)])


with np.load(Path(__file__).with_name('assembly.npz')) as data:
    rotor, housing = (part(data[k]) for k in ('turntable2', 'pan_housing'))
for x in (-15, 15):
    angle = degrees(atan2(x, 81.5))
    moved = rotor.rotate([0, 0, angle])
    # Head and shaft of driver stay inside this 5.7 mm envelope.
    head = sweep(x, 2.85, -2.1)
    shank = sweep(x, 1.5, -5)
    assert (rotor ^ head).volume() > 1, 'Home position should obstruct tool'
    for name, part_, tool in [('deck', moved, head), ('head recess', housing, head),
                              ('through slot', housing, shank)]:
        volume = (part_ ^ tool).volume()
        assert abs(volume) < .001, (x, name, volume)
    print(f'PASS x={x:+} mm, deck {angle:+.3f} degrees, continuous 3 mm adjustment')
print('PASS vertical access, diameter 5.7 mm head and driver, M3 shank to bracket face')
