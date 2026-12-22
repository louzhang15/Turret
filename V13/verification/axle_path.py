"""Check the exported axle geometry and continuous installation sweeps."""
from pathlib import Path
import numpy as np
import manifold3d as m

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
M = m.Manifold
meshes = np.load(Path(__file__).with_name("assembly.npz"))

def solid(key):
    points, index = np.unique(meshes[key].reshape(-1, 3), axis=0, return_inverse=True)
    body = M(m.Mesh(points, index.reshape(-1, 3).astype("uint32")))
    assert str(body.status()) == "No error" and len(body.decompose()) == 1, key
    return body

obstacles = {k: solid(k) for k in ("head", "yoke", "hw_608", "hw_mg90s")}
stack = solid("hw_m8_bolt")
p = meshes["hw_m8_bolt"].reshape(-1, 3).astype(float)
radii = np.hypot(p[:, 1], p[:, 2]-108)
planes = [37, 45.4, 53.4, 55, 71, 72, 77.3]
xs = np.unique(p[:, 0])
assert np.allclose(xs, planes, atol=.001), xs

def sweep(name, body, route):
    for start, end in zip(route, route[1:]):
        # The convex envelope covers every position on a straight translation.
        swept = M.batch_hull([body.translate(start), body.translate(end)])
        assert swept.volume() >= body.volume()-.001
        for key, obstacle in obstacles.items():
            overlap = (swept ^ obstacle).volume()
            assert abs(overlap) < .001, (name, key, start, end, overlap)
    print("PASS", name, "continuous segments", len(route)-1)

rear = [(-20,-85,-12), (-20,0,-12), (0,0,-12), (0,0,0)]
outside = [(60,0,0), (0,0,0)]
segments = []
for a,b,r,label,path in zip(xs, xs[1:], (3.95,7.6,8,3.95,6,7.6),
                            ("tip", "nut", "washer", "shank", "shims", "head"),
                            (outside, rear, rear, outside, outside, outside)):
    vertices = p[((p[:,0]==a) | (p[:,0]==b)) & (abs(radii-r)<.001)]
    body = M.hull_points(vertices)
    assert .995 < body.volume()/(np.pi*r*r*(b-a)) < 1.001, label
    segments.append(body)
    sweep(label, body, path)
reconstructed = M.batch_boolean(segments, m.OpType.Add)
assert (stack-reconstructed).volume() + (reconstructed-stack).volume() < .01
cover = solid("bearing_cover")
assert (stack ^ cover).volume() < .001
sweep("bearing cover", cover, outside)
print("PASS exported stack matches outside-in M8x35 assembly. Nominal fit only.")
