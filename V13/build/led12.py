"""V12 forward indicator. Axial positions use STEP millimetres."""
import cadquery as cq

def rod(r,a,b,x=0):
    return cq.Solid.makeCylinder(r,b-a,(x,a,101),(0,1,0))

def apply(d):
    # Trim, solder and insulate before feeding bare wire ends from front.
    d['head_back']=d['head_back'].cut(rod(2.6,-47,-41)).clean()
    head=d['head'].cut(rod(2.4,-42,173),rod(3.3,170.6,173))
    bezel=rod(9,172,174.4).cut(rod(2.75,171,175))
    for x in (-6.3,6.3):
        bezel=bezel.cut(rod(1.2,171,175,x))
        head=head.cut(rod(.84,166,173,x))
    d['head']=head.clean()
    d['led_bezel']=bezel.clean()
    # Nominal circular flange and domed package, flat omitted conservatively.
    d['hw_led']=rod(2.95,170.6,171.6).fuse(rod(2.5,171.6,176.7),
        cq.Solid.makeSphere(2.5,(0,176.7,101),(0,1,0))).clean()
