"""Build V13 from the preserved V10 STEP and reference meshes."""
from base import cq, np, INPUTS
import controls11,drive11,head11,base,bushing
import bracket_access,led12
from pathlib import Path
import shutil
out = Path(__file__).resolve().parents[1]
(out/'stl').mkdir(exist_ok=True)
def electronics(d):
    def block(x,y,z,w,l,h):
        return cq.Solid.makeBox(w,l,h,(x-w/2,y-l/2,z))
    pcb=block(0,45,-87,90,70,1.5)
    for x in [-41,41]:
        for y in [14,76]:
            pcb=pcb.cut(cq.Solid.makeCylinder(1.8,4,(x,y,-88)))
    for x in (1.46,4,6.54):
        pcb=pcb.cut(cq.Solid.makeCylinder(.65,4,(x,61,-88)))
    for x in (-26.87,-17.13):
        for y in (14.8,18.2):
            pcb=pcb.cut(cq.Solid.makeCylinder(.85,4,(x,y,-88)))
    d['hw_perfboard']=pcb
    d['hw_fuse']=block(-22,16.5,-85.5,18,12,24)
    for name,x,y,w,l in [('nano',-16,32,45,18),('tmc',20,32,25.4,25.4),('regulator',4,61,13,10)]:
        # Watterott board and heatsink plus 16 mm for socket and headers.
        d['hw_'+name]=block(x,y,-85.5,w,l,32 if name=='tmc' else (20 if name=='regulator' else 22))
def triangles(s):
    pts,tris=s.tessellate(.01,.08)
    return np.array([p.toTuple() for p in pts],dtype='f')[np.asarray(tris)]
def orient(k,s):
    if k in ['head','led_bezel']: s=s.rotate((0,0,0),(1,0,0),90)
    if k in ['key_cap']: s=s.rotate((0,0,0),(0,1,0),90)
    if k in ['Reload_key','dock']: s=s.rotate((0,0,0),(0,1,0),-90)
    if k in ['turntable2','pan_housing']:s=s.rotate((0,0,0),(1,0,0),180)
    b=s.BoundingBox()
    return s.translate((-b.xmin,-b.ymin,-b.zmin))
def save(d,hand=False):
    name='Handset' if hand else 'V13'
    fn=('handset' if hand else 'assembly')+'.npz'
    a=cq.Assembly(name=name)
    meshes={k:v for k,v in np.load(INPUTS/'verification'/fn).items() if k in d}
    for k,s in d.items():
        hw=k.startswith('hw_')
        shade='#677887' if hw else '#163450'
        if k in ['camera_carrier','Reload_key','Panel','pinion','hw_trigger','hw_webcam','hw_hall_route']:shade='#F58232'
        if k=='Table_reference':shade='#D9C9AC'
        if k=="hw_led": shade="#FF1B28"
        if k=="led_bezel": shade="#F58232"
        a.add(s,name=k,color=cq.Color(*[int(shade[i:i+2],16)/255 for i in [1,3,5]]))
        if orig.get(k) is s:
            # Left/right clamp pairs share one print file each in V13/clamps.
            if k.endswith(('_L', '_R')):
                if k.endswith('_L'):
                    filename = k[:-2]+'_x2.stl'
                    shutil.copyfile(INPUTS/'clamps'/filename, out/'clamps'/filename)
            elif not hw and k != 'Table_reference':
                # Missing input must stop the build even if an old STL exists.
                shutil.copyfile(INPUTS/'stl'/(k+'.stl'),out/'stl'/(k+'.stl'))
            continue
        print('Revised',k,flush=True)
        assert s.isValid() and len(s.Solids())==1,k
        meshes[k]=triangles(s)
        if k=='hw_grommet':
            bushing.print_shape(s,hand).exportStl(str(out/'stl'/(name+'_guide.stl')),tolerance=.01,angularTolerance=.08)
        if not hw:
            orient(k,s).exportStl(str(out/'stl'/(k+'.stl')),tolerance=.01,angularTolerance=.08,relative=True)
    np.savez_compressed(out/'verification'/fn,**meshes)
    a.export(str(out/(name+'.step')))
if __name__=='__main__':
    (out/'fit-test').mkdir(exist_ok=True)
    (out/'clamps').mkdir(exist_ok=True)
    shutil.copyfile(INPUTS/'fit-test'/'short_screw.stl', out/'fit-test'/'short_screw.stl')
    (out/'verification').mkdir(exist_ok=True)
    d,h=base.load(),base.load(True)
    assert len(d)==31 and len(h)==4
    orig={**d,**h}
    controls11.apply(d,h)
    head11.apply(d)
    led12.apply(d)
    drive11.apply(d)
    bracket_access.apply(d)
    for name,gauge in drive11.coupons().items():
        gauge.exportStl(str(out/'fit-test'/(name+'.stl')),tolerance=.01,angularTolerance=.08)
    electronics(d)
    bushing.apply(d,h)
    save(h,True)
    save(d)
    from spacer import export_spacer
    export_spacer()

