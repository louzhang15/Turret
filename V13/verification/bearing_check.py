"""NSK 6810 interface and mesh sensitivity at the exported gear cross-section."""
from pathlib import Path
import numpy as np
import manifold3d as m
root=Path(__file__).parent
data=np.load(root/'assembly.npz')
def solid(v):
    pts,i=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
    obj=m.Manifold(m.Mesh(pts,i.reshape(-1,3).astype('uint32')))
    assert str(obj.status())=='No error'
    return obj
for name,r,internal in [('6810_seat',32.6,True),('6810_hub',24.9,False)]:
    t=np.fromfile(root.parent/'fit-test'/(name+'.stl'),offset=84,dtype='3f4,(3,3)f4,u2')['f1']
    x=solid(t)
    radii=np.linalg.norm(t[:,:,:2],axis=2)
    actual=(radii.min() if internal else radii.max())
    assert abs(actual-r)<.001,(name,actual)
    print(name,'measured interface diameter',round(float(2*actual),3))
brg=solid(data['hw_NSK_6810'])
assert np.allclose(brg.bounding_box(),[-32.5,-32.5,-6.5,32.5,32.5,.5],atol=.01)
gear=solid(data['pan_gear']).slice(-21)
pin=solid(data['pinion']).slice(-21).translate((0,37.8))
angles=np.linspace(0,6,121)
pairs=[(gear.rotate(a),pin.rotate(-4*a)) for a in angles]
for dist in [37.45,37.6,37.65,37.8,38.,38.35]:
    areas=[(g^p.translate((0,-dist))).area() for g,p in pairs]
    print('Distance mm',dist,'maximum overlap mm² at z=-21',round(max(areas),6),'positions with overlap',sum(v>1e-6 for v in areas))
    if dist>=37.6:
        assert max(areas)<1e-6
print('PASS seat coupons and modelled radial clearance for tested distances >= 37.60 mm. Check actual backlash, no guarantee of torque transfer.')
