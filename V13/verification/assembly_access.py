"""Motion gauges for assembly steps in the V13 illustrated guide. Run with assertions on."""
from pathlib import Path
import numpy as np
import manifold3d as m
M=m.Manifold
def part(tri):
    p,i=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
    s=M(m.Mesh(p,i.reshape(-1,3).astype('uint32')))
    assert str(s.status())=='No error'
    return s
data=np.load(Path(__file__).with_name('assembly.npz'))
assert __debug__, "Run without -O"
d={k:part(data[k]) for k in ['hw_608','head','yoke','camera_carrier','hw_webcam','hw_mg90s','bearing_cover','motor_bracket','hw_nema17','pan_gear','pinion','turntable2']}
def axle(a,b,r):
    return M.cylinder(b-a,r,r,96).rotate([0,90,0]).translate([a,0,108])
def sweep(label,body,steps,against):
    for i,delta in enumerate(steps):
        for name in against.split():
            v=(body.translate(delta)^d[name]).volume()
            assert v<.001,(label,name,delta,v)
    print('PASS',label,i+1,'positions')
fork='yoke hw_608'
sweep('608 from inside',d['hw_608'],[[-x,0,0] for x in range(41)],'yoke')
# The reference servo includes the removable horn disc from x=-61 to -59.
horn=d['hw_mg90s'] ^ M.cube([10,40,40],True).translate([-56,0,108])
sweep('Head down with horn',d['head']+horn,[[0,0,x] for x in range(76)],fork)
sweep('Servo without horn from left',d['hw_mg90s']-horn,[[-x,0,0] for x in range(45)],fork+' head')
sweep('Centre driver',axle(-59,140,3),[[0,0,0]],fork+' head')
nut=axle(45.4,53.4,7.6)+axle(53.4,55,8)
path=[[-20,y,-12] for y in range(-85,1)]+[[x,0,-12] for x in range(-19,1)]+[[0,0,z] for z in range(-11,1)]
sweep('Nut and washer from rear',nut,path,fork+' head')
shaft=axle(37,72,3.95)+axle(72,77.3,7.6)+axle(71,72,6)
sweep('Outside-in bolt and shims',shaft,[[x,0,0] for x in range(55)],fork+' head')
sweep('Right socket outside diameter 17.9',axle(72,160,8.95),[[0,0,0]],fork+' head')
sweep('Full reversed stack with cover',shaft+nut,[[0,0,0]],fork+' head bearing_cover')
sweep('Carrier with board',d['camera_carrier']+d['hw_webcam'],[[0,y,10] for y in range(85,-1,-1)]+[[0,0,z] for z in range(9,-1,-1)],'head yoke')
sweep('Hall lead over edge',M.cube([5,18,2],True).translate([0,-13,-29]),[[0,0,0]],'motor_bracket hw_nema17 pan_gear pinion turntable2')
route=part(data['hw_hall_route'])
sweep('Hall sensor and lead down before deck',route,[[0,0,z] for z in range(25,-1,-1)],'motor_bracket hw_nema17 pinion')
gap=d['pan_gear'].bounding_box()[2]-route.bounding_box()[5]
assert gap>3.19,gap
print('PASS sensor envelope to rotating gear, minimum vertical gap mm',round(gap,2))
plug=M.cube([16,8,80],True).translate([0,0,-25])
for dy in np.linspace(-1.5,1.5,31):
    for shape in [route,d['motor_bracket']]:
        assert abs((shape.translate([0,dy,0])^plug).volume())<.001,dy
print('PASS 16 x 8 central plug envelope at 31 bracket offsets')
print('Nominal clearance tests only. Tool swing, screw threads, wire ends, extra horn hardware and actual tolerances require physical tests.')
