"""V11 removable camera saddle and slotted hobby servo interface. World mm."""
import cadquery as cq

def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,(x0,y0,z0))

def apply(d):
    head = d['head']
    # The servo shaft stays on the original pivot. Leave the ear pilots
    # intact and give both sides of the body 0.4 mm nominal clearance.
    d['yoke'] = d['yoke'].cut(box(-73,-63,-6.35,17.25,101.5,114.5)).clean()
    for sign in (-1,1):
        slot = (cq.Workplane('YZ',origin=(-61,0,108+sign*9.5))
                .slot2D(6.4,2.4,90).extrude(8).val())
        head = head.cut(slot)
    # Open back and open sides accommodate wire exit on either end.
    # The PCB sits on a shelf between shallow fore and aft lips.
    carrier = box(-28,28,-22,-0.4,115,118)
    for x in (-21,21):
        bore = cq.Solid.makeCylinder(1.75,12,(x,-15,110))
        head = head.cut(bore)
        carrier = carrier.cut(bore)
    carrier = carrier.fuse(box(-14,14,-9,-0.4,117.5,126))
    carrier = carrier.fuse(box(-14,14,-9,-7,125,127.3))
    carrier = carrier.fuse(box(-14,14,-1.6,-0.4,125,127.3))
    d['camera_carrier'] = carrier.clean()
    d['hw_webcam'] = box(-12.5,12.5,-6.7,-1.9,126,134)
    d['head'] = head.clean()

def verify(d):
    for k in ['head','yoke','camera_carrier','hw_webcam']:
        assert d[k].isValid() and len(d[k].Solids())==1,k
    def clear(s,keys):
        for k in keys:
            v=s.intersect(d[k]).Volume()
            assert v<1e-5,(k,v)
    clear(d['camera_carrier'],['head','hw_webcam'])
    clear(d['hw_mg90s'],['head','yoke'])
    clear(box(-72,-64,-6.15,17.05,101.7,114.3),['yoke'])
    for x in (-21,21):
        shaft=cq.Solid.makeCylinder(1.5,10,(x,-15,109))
        nut=cq.Solid.makeCylinder(3.25,2.5,(x,-15,109.5))
        cap=cq.Solid.makeCylinder(2.8,3,(x,-15,118))
        clear(shaft.fuse(nut,cap),['camera_carrier','head'])
    for radius in (7.5,9,10,11.5):
        for sign in (-1,1):
            clear(cq.Solid.makeCylinder(1,6,(-60,0,108+sign*radius),(1,0,0)),['head'])
    print('PASS carrier, fasteners, camera, servo pocket, radial horn slots')

if __name__=='__main__':
    from base import load
    d=load()
    apply(d)
    verify(d)
