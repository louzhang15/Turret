"""V13 handheld controls and captive magnetic key. Lengths in mm."""
import cadquery as cq

def box(x,y,z,a,b,c):
    return cq.Solid.makeBox(a,b,c,(x,y,z))

def rod(x,end,r,y=0):
    return cq.Solid.makeCylinder(r,end-x,(x,y,-60),(1,0,0))

def apply(d,h):
    # Add interior bosses instead of cutting through the shell at its thinnest.
    for y in (-30,30):
        pad=rod(99,104,5,y).cut(rod(98,105,1.75,y))
        d['pan_housing']=d['pan_housing'].fuse(pad).clean()
    # Key rear bore leads into a blind pocket behind a 1.4 mm printed face.
    key=d['Reload_key'].fuse(rod(120,126,7.7)).cut(rod(121.4,127,3.3))
    # Fill the old finger recesses so the cap screws bite on every side.
    for y in (-17.5,12.5):
        key=key.fuse(box(166,y,-67,2,5,14))
    # Stem stops short of the bore step. The nib holds the magnet with 0.1 play.
    cap=box(168,-17,-68,2.4,34,16).fuse(rod(126.5,168,6.8),rod(124.5,126.5,2.75))
    for y in [-12,12]:
        key=key.cut(rod(162,169,.84,y))
        cap=cap.cut(rod(167,171,1.2,y))
    d['Reload_key']=key.clean()
    d['key_cap']=cap.clean()
    del d['hw_plug'],d['hw_jack']
    d['hw_key_magnet']=rod(121.4,124.4,3)
    # Hall face points outwards. Feed the sensor from -X before attaching dock.
    # The open tail of its pocket also provides space for bent and insulated legs.
    d['dock']=d['dock'].fuse(rod(112,119.5,6)).cut(
        box(111,-2.5,-64.5,7.7,5,6.5)).clean()
    d['hw_key_hall']=box(117,-2.1,-61.7,1.7,4.2,3.4)
    # Flat lands for adjustable adhesive placement independent of PCB screw pattern.
    for y in (-13,9):
        h['Console']=h['Console'].fuse(box(-59,y,2.8,41,4,15)).clean()
    stick=h['hw_stick'].cut(box(-60,-14,17,42,28,2.6))
    h['hw_stick']=stick.fuse(box(-56,-13,18,34,26,1.6)).clean()
    # Retain conservative flange, terminal and button travel envelope.
    nut=cq.Solid.makeCylinder(11.5,4,(39,0,30))
    h['hw_trigger']=h['hw_trigger'].fuse(nut).clean()

if __name__=='__main__':
    from base import load
    from itertools import combinations
    d,h=load(),load(True)
    apply(d,h)
    for k,s in {**h,**{k:d[k] for k in ['pan_housing','Reload_key','key_cap','hw_key_hall','hw_key_magnet']}}.items():
        print(k,s.isValid(),len(s.Solids()),flush=True)
        assert s.isValid() and len(s.Solids())==1
    for y in (-30,30):
        wall=d['pan_housing']
        # Full annular support for 5.5 AF M3 hex nut, 2.4 thick.
        witness=rod(99,99.2,3.2,y).cut(rod(98,100,1.8,y))
        assert witness.cut(wall).Volume()<1e-5
        assert rod(96.6,99,3.2,y).intersect(wall).Volume()<1e-5
        assert rod(95,115,1.5,y).intersect(wall).Volume()<1e-5
        assert rod(95,115,1.5,y).intersect(d['dock']).Volume()<1e-5
    print('PASS 2 nut seats and shank paths',flush=True)
    for group in [h,{k:d[k] for k in ['dock','Reload_key','key_cap','hw_key_hall','hw_key_magnet','pan_housing']}]:
        for a,b in combinations(group,2):
            vol=group[a].intersect(group[b]).Volume()
            assert vol<1e-5,(a,b,vol)
    print('PASS 21 stationary pairs',flush=True)

