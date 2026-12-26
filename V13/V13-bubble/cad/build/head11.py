"""V11 removable camera saddle and slotted hobby servo interface. World mm.

V13-rev (FIX-03): Added 0.60 mm underside clearance relief above the M8x35 tilt
bolt tip (x=35..43, y=-4.5..4.5, z=111.8..112.6) so bolt tolerances never graze
the camera shelf underside (baseline vertical gap was only 0.05 mm; guide p.14
advised hand-filing). Leaves 2.40 mm solid shelf wall well outside saddle screws.
"""
import cadquery as cq

M8_TIP_RELIEF_DEPTH = 0.60    # Removes z=112.0..112.6 above bolt tip (leaves 2.4 mm shelf)
CAMERA_SCREW_X = 21.0         # 42 mm saddle bolt spacing
CAMERA_SCREW_Y = -15.0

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
    # FIX-03: Relief pocket under camera shelf right edge over M8x35 bolt tip
    head = head.cut(box(35.0, 43.0, -4.5, 4.5, 111.8, 112.0 + M8_TIP_RELIEF_DEPTH))
    # Open back and open sides accommodate wire exit on either end.
    # The PCB sits on a shelf between shallow fore and aft lips.
    carrier = box(-28,28,-22,-0.4,115,118)
    for x in (-CAMERA_SCREW_X, CAMERA_SCREW_X):
        bore = cq.Solid.makeCylinder(1.75,12,(x,CAMERA_SCREW_Y,110))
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
