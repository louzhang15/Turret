"""V11 camera platform drive interfaces. Dimensions in mm, global STEP axes."""
import cadquery as cq


def cyl(r, z0, z1, x=0, y=0):
    return cq.Solid.makeCylinder(r, z1-z0, (x,y,z0))


def spin(shape, deg):
    return shape.rotate((0,0,0),(0,0,1),deg)


def slot(x,y,d,travel,z0,z1,angle=0):
    return (cq.Workplane('XY',origin=(x,y,z0)).slot2D(d+travel,d,angle)
            .extrude(z1-z0).val())


def dshaft(r,flat,z0,z1):
    return cyl(r,z0,z1,0,-37.8).cut(cq.Solid.makeBox(5,10,30,(flat,-42.8,z0-1)))


def axle(r,a,b):
    return cq.Solid.makeCylinder(r,b-a,(a,0,108),(1,0,0))


def ring(ro,ri,a,b):
    return cyl(ro,a,b).cut(cyl(ri,a-1,b+1))

def coupons():
    return {'6810_hub':ring(24.9,21,0,5),'6810_seat':ring(36,32.6,0,5)}

def apply(d):
    deck=d['pan_housing']
    rotor=d['turntable2']
    # Fill both sets of obsolete mounting bores and the access port.
    deck=deck.fuse(cyl(8.2,-5,0,0,66))
    for angle in range(0,360,90):
        rotor=rotor.fuse(spin(cyl(3,8,14.1,66),angle))
        deck=deck.fuse(spin(cyl(2.5,-5,0,90),angle+45))
        # Non-contact anti-tip stops under the rotating plate.
        rotor=rotor.fuse(spin(cyl(7,.5,8.5,88),angle+45))
    # NSK 6810 open bearing. Abutments da 52.25 and Da 62.4.
    deck=deck.fuse(ring(38,27,-10,-4))
    deck=deck.cut(cyl(31.2,-8,1)).cut(cyl(32.6,-6.5,1))
    rotor=rotor.fuse(ring(24.9,23,-6.5,1),ring(26.125,23,.5,3),ring(37,23,2.5,8.5))
    # The removable gear doubles as an axial keeper, clear of both races.
    d['pan_gear']=d['pan_gear'].fuse(ring(28.6,24.4,-17.5,-10.6)).clean()
    for x in (-15,15):
        deck=deck.cut(slot(x,-81.5,6.5,3,-2.1,1,90))
    d['pan_housing']=deck.clean()
    d['turntable2']=rotor.clean()
    del d['hw_lazy_susan']
    d['hw_NSK_6810']=ring(32.5,25,-6.5,.5)
    # Allow for shaft flat 4.6 across at the high limit and the round
    # shoulder extending 4.2 mm above the motor face at z=-41.
    d['pinion']=d['pinion'].cut(dshaft(2.65,2.28,-36,-16)).clean()
    d['hw_shaft']=dshaft(2.5,2.10,-39,-17)
    # Washer at the inboard nut, five 0.2 shims at the outer end of the
    # bearing inner race. Hex heads represented by their swept envelopes.
    d['hw_m8_bolt']=axle(3.95,37,72).fuse(
        axle(7.6,45.4,53.4),axle(8,53.4,55),axle(6,71,72),axle(7.6,72,77.3)).clean()
    # V13-bubble: Standardized flat 2x M3 Hall carrier mounting socket on motor_bracket
    # at (x=+/-12.0, y=-15.5, z=-36.0) — accepts BOTH home_hall_carrier_SENSM10 and
    # home_hall_carrier_TO92 without modifying motor_bracket or NEMA 17 slots.
    # Keeps the original V11 lower wall block closing the blind cable exit (z=-41..-36).
    box=cq.Solid.makeBox
    d['motor_bracket']=d['motor_bracket'].fuse(box(6,4,5,(-3,-24,-41)))
    # Shave obsolete V10 TO-92 stub flush to z=-36.0 so replaceable carriers sit dead-flat
    d['motor_bracket']=d['motor_bracket'].cut(box(8.8,9.4,9.0,(-4.4,-26.8,-36.0)))
    for x in (-12.0, 12.0):
        d['motor_bracket']=d['motor_bracket'].cut(cq.Solid.makeCylinder(1.45, 5.5, (x, -15.5, -41.2)))
    d['motor_bracket']=d['motor_bracket'].clean()
    d['hw_hall_route']=box(4.4,3.4,1.8,(-2.2,-23.7,-30)).clean()


if __name__=='__main__':
    from base import load
    d=load()
    apply(d)
    for k in ('pinion','hw_shaft','pan_housing','turntable2','hw_NSK_6810','hw_m8_bolt','pan_gear'):
        assert d[k].isValid() and len(d[k].Solids())==1,k
    def clear(a,b):
        v=a.intersect(b).Volume()
        assert v<1e-5,v
    clear(d['pinion'],d['hw_shaft'])
    for name in ('yoke','hw_608','head','head_back','bearing_cover'):
        clear(d['hw_m8_bolt'],d[name])
    seat,hub,gear,brg=[d[k] for k in ('pan_housing','turntable2','pan_gear','hw_NSK_6810')]
    clear(seat,ring(32.59,25,-6.5,8))
    clear(hub,ring(32.5,24.91,-17,.5))
    clear(seat,brg)
    clear(hub,brg)
    clear(gear,seat)
    clear(gear,hub)
    # Only the specified narrow race shoulders can carry thrust.
    for part,gauge in [(hub,ring(26.125,24.9,.5,.7)),(seat,ring(32.6,31.2,-6.7,-6.5))]:
        assert gauge.cut(part).Volume()<1e-6
    # Confirm the gear captures the deck with 0.6 mm axial play.
    clear(gear.translate((0,0,.59)),seat)
    assert gear.translate((0,0,.61)).intersect(seat).Volume()>1
    clear(hub.translate((0,0,-.49)),seat)
    assert hub.translate((0,0,-.51)).intersect(seat).Volume()>1
    for x in (-15,15):
        for y in (-83,-81.5,-80):
            clear(d['pan_housing'],cyl(2.85,-2.1,-0.45,x,y))
    print('PASS drive solids, axle, shaft, NSK seat and hub insertion, both shoulders, axial capture, anti-tip stops, six bracket head positions')
