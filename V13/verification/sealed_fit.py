"""Check the 50 x 65 x 7 sealed replacement directly against V13.step."""
from pathlib import Path
import cadquery as cq
root=Path(__file__).resolve().parents[1]
parts=cq.importers.importStep(str(root/'V13.step')).solids().vals()
assert len(parts)==42
def ring(inside,outside,z,h):
    return cq.Workplane('XY',origin=(0,0,z)).circle(outside/2).circle(inside/2).extrude(h).val()
candidate=ring(50,65,-6.5,7)
def near(s):
    b=s.BoundingBox()
    return b.zmin<.51 and b.zmax>-6.51 and b.xmin<33 and b.xmax>-33 and b.ymin<33 and b.ymax>-33
neighbors=[s for s in parts if near(s)]
matches=[s for s in neighbors if abs(s.Volume()-candidate.Volume())<.001 and candidate.cut(s).Volume()<.001]
assert len(matches)==1
neighbors.remove(matches[0])
def overlap(gauge):
    return sum(s.intersect(gauge).Volume() for s in neighbors)
for name,g in [('replacement',candidate),('0.09 radial margin',ring(49.82,65.18,-6.5,7))]:
    v=overlap(g)
    print(name,'interference mm3',v)
    assert v<1e-5
for name,g in [('inner shoulder',ring(50,52.25,.5,.1)),('outer shoulder',ring(62.4,65,-6.6,.1))]:
    assert abs(overlap(g)-g.Volume())<1e-5
    print(name,'contact region confirmed')
for g in [ring(52.26,62.39,.5,.5),ring(52.26,62.39,-7,.5)]:
    assert overlap(g)<1e-5
print('PASS envelope and shoulder locations. Seller does not dimension the seals. Check actual race contact and drag.')

