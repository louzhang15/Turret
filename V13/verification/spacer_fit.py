"""Printed tilt spacer against the shim stack it replaces. Lengths in mm."""
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
assert __debug__
v=np.fromfile(root/'stl/axle_spacer.stl',offset=84,dtype='3f4,(3,3)f4,u2')['f1']
r=np.hypot(v[...,0],v[...,1])
size=v.max((0,1))-v.min((0,1))
bore,outer,thick=2*r.min(),2*r.max(),size[2]
b=np.load(Path(__file__).with_name('assembly.npz'))['hw_m8_bolt']
x=np.round(b[...,0],3)
R=np.hypot(b[...,1],b[...,2]-108)
ring=x[np.isclose(R,6,atol=.02)]
gap=ring.max()-ring.min()
assert abs(gap-1)<.01 and abs(thick-gap)<.01,(gap,thick)
assert abs(outer-11.5)<.05,outer
assert 8.2<bore<8.4,bore
flat=r[np.isclose(v[...,2],v[...,2].max(),atol=.01)]
assert 9.2<2*flat.min()<9.4,flat.min()
bearing=np.pi/4*(outer**2-bore**2)
print('PASS spacer bore %.2f, outside %.2f, thickness %.2f, matches %.2f shim gap in the axle stack'%(bore,outer,thick,gap))
print('Contact area %.1f mm2. Recheck axle play after 24 h, since printed plastic can creep.'%bearing)
