"""Allocated component envelopes and cable pass-throughs. Does not model traces."""
import manifold3d as m
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
M=m.Manifold
def load(name):
    out={}
    for key,tri in np.load(root/(name+'.npz')).items():
        pts,i=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
        out[key]=M(m.Mesh(pts,i.reshape(-1,3).astype('uint32')))
        assert str(out[key].status())=='No error'
    return out
d=load('assembly')
h=load('handset')
def clear(obj,others):
    for name,s in others.items():
        v=(obj^s).volume()
        assert v<.001,(name,v)
for obj,start in [(d,(30,-115,-60)),(h,(0,27,15))]:
    clear(M.cylinder(22,3.1,3.1,64).rotate((-90,0,0)).translate(start),obj)
print('PASS Cat6 patch cable, 6.2 mm allowance, through both assembled guides')
def envelope(x,y,w,l,z):
    return M.cube((w,l,z)).translate((x-w/2,y-l/2,-85.5))
driver=envelope(20,32,15,25,32)
assert (driver-d['hw_tmc']).volume()<.001
clear(driver,{k:v for k,v in d.items() if k!='hw_tmc'})
print('PASS Watterott 15 x 25 footprint plus heatsink and socket within 32 high allocation')
for i,y in enumerate([49,54.08,59.16,64.24,69.32,74.40]):
    part=envelope(-22,y,13,3.5,5)
    clear(part,d)
    d['resistor'+str(i)]=part
print('PASS six 13 x 3.5 x 5 resistor envelopes on perfboard at 5.08 mm spacing')
for name,part in [('diode',envelope(28,56,22,7,9)),('ceramic',envelope(25,66,6,4,7)),('key_ceramic',envelope(33,66,6,4,7))]:
    clear(part,d)
    d[name]=part
print('PASS diode and optional ceramic placement envelopes. Mount bypass near sensor and check actual leads.')
