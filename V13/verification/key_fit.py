"""V13 Hall reload key, service paths and replacement PCB holes (mm)."""
from pathlib import Path
import numpy as np
import manifold3d as m
M=m.Manifold
assert __debug__
def solid(t):
 p,i=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 s=M(m.Mesh(p,i.reshape(-1,3).astype('uint32')))
 assert str(s.status())=='No error'
 return s
data=np.load(Path(__file__).with_name('assembly.npz'))
def pick(k):return solid(data[k])
key,cap,hall,mag,dock,shell,pcb=map(pick,['Reload_key','key_cap','hw_key_hall','hw_key_magnet','dock','pan_housing','hw_perfboard'])
def rod(x,u,r,y=0):
 return M.cylinder(u-x,r,r,72).rotate([0,90,0]).translate([x,y,-60])
def clear(a,b):
 assert abs((a^b).volume())<.001
clear(rod(121.4,180,3.1),key)
assert abs((rod(120,121.4,3)^key).volume())>39
assert abs((rod(126.7,128.4,3)^cap).volume())>47
nib=cap.bounding_box()[0]-mag.bounding_box()[3]
assert .05<nib<.2,nib
gap=mag.bounding_box()[0]-hall.bounding_box()[3]
assert abs(gap-2.7)<.01
for x in range(51):
 clear(cap.translate((x,0,0)),key)
 clear(cap.translate((x,0,0)),mag)
for y in (-12,12):
 clear(rod(168,172,1,y),cap)
 clear(rod(164.4,168,.83,y),key)
 assert (rod(164.4,168,1,y)^key).volume()>2
# Full plastic around both M2 screws, and a real wall under the sensor pocket.
for y in (-12,12):
 clear(rod(164.4,168,1.6,y)-rod(164.4,168,.9,y)-key,M.cube((9,60,30),True).translate((166,0,-60)))
assert abs((M.cube((3,5,.7)).translate((113,-2.5,-65.2))^dock).volume()-10.5)<.05
print('PASS screw bite, pocket wall, magnet play %.2f'%nib)
print('PASS magnet path, blind floor, gap %.2f, cap insertion at 51 offsets and M2 pilot locations'%gap)
clear(M.cube((12,4.4,3.6)).translate((106.7,-2.2,-61.8)),dock)
lead=M.cube((23,4.2,1.7)).translate((95,-2.1,-64.4))
for part in [shell,dock]:clear(lead,part)
print('PASS Hall insertion plus lead corridor. Bench check polarity, potting, bends and switching distance.')
for x,y,r in [(x,y,.84) for x in (-26.87,-17.13) for y in (14.8,18.2)]+[(x,61,.64) for x in (1.46,4,6.54)]:
 clear(M.cylinder(6,r,r,64).translate((x,y,-89)),pcb)
 assert (M.cylinder(6,r+.10,r+.10,64).translate((x,y,-89))^pcb).volume()>.2
print('PASS 4 fuse and 3 regulator hole gauges. Verify actual copper and lead locations before drilling.')
