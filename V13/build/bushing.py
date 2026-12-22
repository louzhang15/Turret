"""Single flange PETG cable guides. Bond in the stationary openings."""
import cadquery as cq

def guide(hand):
    length,outer=(5.5,4.25) if hand else (12,5.75)
    lip=outer+2
    profile=[(3.95,0),(lip,0),(lip,2),(outer,2),(outer,length),
             (3.75,length),(3.35,length-.4),(3.35,.6)]
    return cq.Workplane('XZ').polyline(profile).close().revolve().val()

def apply(d,h):
    d['hw_grommet']=guide(False).rotate((0,0,0),(1,0,0),-90).translate((30,-111,-60))
    h['hw_grommet']=guide(True).rotate((0,0,0),(1,0,0),90).translate((0,40,15))

def print_shape(s,hand):
    return (s.translate((0,-40,-15)).rotate((0,0,0),(1,0,0),-90) if hand
            else s.translate((-30,111,60)).rotate((0,0,0),(1,0,0),90))

if __name__=='__main__':
    from base import load
    d,h=load(),load(True)
    apply(d,h)
    for group,wall,pt in [(h,'Console',(0,30,15)),(d,'pan_housing',(30,-115,-60))]:
        s=group['hw_grommet']
        gauge=cq.Solid.makeCylinder(3.25,20,pt,(0,1,0))
        assert s.isValid() and len(s.Solids())==1
        assert abs(print_shape(s,group is h).BoundingBox().zmin)<1e-6
        for a,b in [(s,group[wall]),(gauge,s),(gauge,group[wall])]:
            assert a.intersect(b).Volume()<1e-5
        print('PASS',wall,'guide and 6.5 mm cable gauge')
