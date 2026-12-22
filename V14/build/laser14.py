"""V14 laser nose and handset panel, built on the V13 STEP files. Lengths in mm.

Run from this folder's parent with CadQuery and the V13 folder beside V14.
"""
from pathlib import Path
import cadquery as cq
import numpy as np

here = Path(__file__).resolve().parents[1]
v13 = here.parent / 'V13'
AXIS = 101                    # Barrel height
FACE = 172                    # Front face of the V12 and V13 head
MODULE_R, MODULE_L = 3.5, 21  # Quarton VLM-650-03 LPT


def rod(r, a, b, x=0):
    return cq.Solid.makeCylinder(r, b-a, (x, a, AXIS), (0, 1, 0))


def nose():
    s = rod(9, FACE, FACE+2.4).fuse(rod(5.6, FACE+2.4, FACE+23))
    s = s.cut(rod(MODULE_R+.1, FACE-1, FACE+21.4), rod(2.5, FACE+21, FACE+24))
    for x in (-6.3, 6.3):
        s = s.cut(rod(1.2, FACE-1, FACE+3, x), rod(2.05, FACE+2.4, FACE+4.9, x),
                  rod(1.6, FACE+4.9, FACE+24, x))
    return s.clean()


def module():
    return rod(MODULE_R, FACE+.2, FACE+.2+MODULE_L)


def toggle():
    """Sub-miniature toggle switch envelope: body, lugs, bushing, nut and lever."""
    def block(w, l, z, h):
        return cq.Solid.makeBox(w, l, h, (3-w/2, -8-l/2, z))
    return block(8.4, 13.4, 24, 10).fuse(
        block(2, 12, 18, 6), cq.Solid.makeCylinder(3, 9, (3, -8, 34)),
        cq.Solid.makeCylinder(5.5, 3, (3, -8, 37)), cq.Solid.makeCylinder(1.5, 18, (3, -8, 37))).clean()


def load(step, npz):
    solids = cq.importers.importStep(str(step)).solids().vals()
    box = [np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax]) for b in (s.BoundingBox() for s in solids)]
    meshes, out = dict(np.load(npz)), {}
    for name, m in meshes.items():
        want = np.r_[m.min((0, 1)), m.max((0, 1))]
        gap = [abs(b-want).max() for b in box]
        i = int(np.argmin(gap))
        assert gap[i] < .15, (name, gap[i])
        out[name] = solids[i]
    assert len(out) == len(solids)
    return out, meshes


def mesh(s):
    p, t = s.tessellate(.01, .08)
    return np.array([v.toTuple() for v in p], dtype='f')[np.asarray(t)]


def save(name, parts, meshes, changed, npz):
    a = cq.Assembly(name=name)
    for k, s in parts.items():
        c = '#677887' if k.startswith('hw_') else '#163450'
        if k in ('camera_carrier', 'Reload_key', 'Panel', 'pinion', 'hw_trigger', 'hw_webcam', 'laser_nose'):
            c = '#F58232'
        c = {'Table_reference': '#D9C9AC', 'hw_laser': '#D4A93A', 'hw_laser_switch': '#FF1B28'}.get(k, c)
        a.add(s, name=k, color=cq.Color(*[int(c[i:i+2], 16)/255 for i in (1, 3, 5)]))
    for k in changed:
        assert parts[k].isValid() and len(parts[k].Solids()) == 1, k
        meshes[k] = mesh(parts[k])
    assert set(meshes) == set(parts)
    np.savez_compressed(here/'verification'/npz, **meshes)
    a.export(str(here/(name+'.step')))


def print_stl(name, s):
    t = mesh(s)
    t = t - t.min((0, 1))
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    out = np.zeros(len(t), dtype=[('n', '<3f4'), ('v', '<(3,3)f4'), ('a', '<u2')])
    out['n'] = n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    out['v'] = t
    (here/'stl'/(name+'.stl')).write_bytes(b'\0'*80+np.uint32(len(t)).tobytes()+out.tobytes())


if __name__ == '__main__':
    d, m = load(v13/'V13.step', v13/'verification/assembly.npz')
    for k in ('led_bezel', 'hw_led'):
        del d[k], m[k]
    d['laser_nose'], d['hw_laser'] = nose(), module()
    save('V14', d, m, ('laser_nose', 'hw_laser'), 'assembly.npz')
    print_stl('laser_nose', d['laser_nose'].rotate((0, 0, 0), (1, 0, 0), 90))
    h, m = load(v13/'Handset.step', v13/'verification/handset.npz')
    h['Panel'] = h['Panel'].cut(cq.Solid.makeCylinder(3.2, 5, (3, -8, 33))).clean()
    h['hw_laser_switch'] = toggle()
    save('V14_handset', h, m, ('Panel', 'hw_laser_switch'), 'handset.npz')
    print_stl('Panel', h['Panel'])
    print('PASS V14.step', len(d), 'solids, V14_handset.step', len(h), 'solids')
