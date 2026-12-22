"""Check the printed meshes and handset. Only inspect V13 print outputs, excluding the CAD inputs."""
import numpy as np
from pathlib import Path
from itertools import combinations
import manifold3d as m
def part(v):
 pts,i=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
 b=m.Manifold(m.Mesh(pts,i.reshape(-1,3).astype('uint32')))
 assert str(b.status())=='No error' and len(b.decompose())==1
 e=np.sort(i.reshape(-1,3)[:,[0,1,1,2,2,0]].reshape(-1,2))
 assert np.all(np.unique(e,axis=0,return_counts=True)[1]==2)
 return b
root = Path(__file__).resolve().parents[1]
files = sorted(f for folder in ('stl', 'clamps', 'fit-test') for f in (root / folder).glob('*.stl'))
assert len(files)==28,len(files)
for f in files:
 v=np.fromfile(f,offset=84,dtype="3f4,(3,3)f4,u2")['f1']
 print(f.relative_to(root),round(part(v).volume(),2))
d={k:part(v) for k,v in np.load(root / 'verification/handset.npz').items()}
for a,b in combinations(d,2):
 assert (d[a]^d[b]).volume()<.001,(a,b)
for a in range(-18,19,3):
 for b in range(-18,19,3):
  cap=d['hw_stick']^m.Manifold.cube([70,60,30],True).translate([-34,0,47.6])
  cap=cap.translate([34,0,-30]).rotate([a,b,0]).translate([-34,0,30])
  assert (cap^d['Panel']).volume()<.001,(a,b)
print('PASS 28 STL meshes, 10 static handset pairs, 169 stick attitudes')




