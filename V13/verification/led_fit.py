"""Verify LED, bezel, fasteners and insulated wire allowances in exported geometry."""
import numpy as np,manifold3d as m
from pathlib import Path
root=Path(__file__).parent
M=m.Manifold
assert __debug__
def solid(t):
 p,i=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 s=M(m.Mesh(p,i.reshape(-1,3).astype('uint32')))
 assert str(s.status())=='No error'
 return s
d={k:solid(v) for k,v in np.load(root/'assembly.npz').items()}
def clear(s,parts):
 for name,b in parts.items():
  overlap=abs((s^b).volume())
  assert overlap<.001,(name,overlap)
def rod(r,start,end,x=0):
 return M.cylinder(end-start,r,r,80).rotate([-90,0,0]).translate([x,start,101])
# Front insertion sweep of maximum flange plus package; slide retainer over lens.
clear(rod(3.075,170.6,210),{'head':d['head']})
clear(rod(2.625,171.85,181),{'bezel':d['led_bezel']})
assert (rod(2.825,172,172.2)^d['led_bezel']).volume()>.1
for i in range(41):
 clear(d['led_bezel'].translate([0,i,0]),{k:d[k] for k in ['hw_led','head']})
print("PASS front insertion, flange +/-0.25 and lens +/-0.25 mm, 41 bezel offsets")
for x in [-6.3,6.3]:
 clear(rod(1,172,174.4,x),{'bezel':d['led_bezel']})
 clear(rod(.83,168.4,172,x),{'head':d['head']})
 assert (rod(1,168.4,172,x)^d['head']).volume()>2
 clear(rod(2.7,174.4,260,x),{'LED':d['hw_led']})
print("PASS 2x M2x6, 3.6 mm engagement, 2.4 bottom reserve and 5.4 OD driver")
for x in [-1.27,1.27]:
 clear(rod(.95,-70,170.6,x),{k:b for k,b in d.items() if k!='hw_led'})
print('PASS two insulated 1.9 mm splice envelopes on 2.54 pitch through head and rear')
servo=np.loadtxt(root/'servo-path-mm.csv',delimiter=',',skiprows=1)
balls=[M.sphere(2,24).translate(p) for p in servo]
obstacles={**d,'usb':M.cylinder(85,2.5,2.5,48).translate([-6,3,-40])}
obstacles.update({f'servo{i}':M.batch_hull([a,b]) for i,(a,b) in enumerate(zip(balls,balls[1:]))})
for x in [-3,-1]:
 clear(M.cylinder(60,.65,.65,48).translate([x,5.5,-43]),obstacles)
print('PASS two 1.30 OD gauges through hub beside 5 OD USB and 4 OD servo. Above-hub loop flex, strain relief, beam alignment and actual hardware require physical verification.')
