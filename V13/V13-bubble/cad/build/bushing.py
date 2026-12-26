"""Single flange PETG cable guides. Bond in the stationary openings.

V13-rev (FIX-01): Enlarged Handset_guide shank from OD 8.50 -> 10.00 mm
(flange 12.50 -> 14.00 mm) and matching Console rear cable bore 9.00 -> 10.50 mm
so the shank wall increases from 0.90 mm (p01 0.60 mm) to 1.65 mm (>4 walls
with a 0.4 mm nozzle on Bambu Lab A1 PETG). Bore remains ID 6.70 mm for <=6.2 mm Cat6.
"""
import cadquery as cq

HANDSET_BORE_HOLE_D = 10.50   # Console wall hole (was 9.00 mm)
HANDSET_GUIDE_OD = 10.00      # Shank OD (was 8.50 mm -> wall 1.65 mm vs 0.90 mm)
HANDSET_GUIDE_LIP_OD = 14.00  # Flange OD (was 12.50 mm)
HANDSET_GUIDE_LEN = 5.50
BASE_GUIDE_OD = 11.50         # Unchanged (wall 2.40 mm)
BASE_GUIDE_LIP_OD = 15.50
BASE_GUIDE_LEN = 12.00
CABLE_BORE_ID = 6.70          # For <= 6.2 mm Cat6 jacket
EXIT_CHAMFER = 0.30           # Slightly gentler chamfer to avoid thin edge

def guide(hand):
    length, outer, lip = (
        (HANDSET_GUIDE_LEN, HANDSET_GUIDE_OD / 2.0, HANDSET_GUIDE_LIP_OD / 2.0)
        if hand else
        (BASE_GUIDE_LEN, BASE_GUIDE_OD / 2.0, BASE_GUIDE_LIP_OD / 2.0)
    )
    ri = CABLE_BORE_ID / 2.0
    ch = EXIT_CHAMFER
    profile=[(ri + 0.55, 0), (lip, 0), (lip, 2.0), (outer, 2.0), (outer, length),
             (ri + ch, length), (ri, length - ch), (ri, 0.55)]
    return cq.Workplane('XZ').polyline(profile).close().revolve().val()

def apply(d,h):
    # FIX-01: Widen Console rear cable hole to match thickened Handset_guide
    hole_cut = cq.Solid.makeCylinder(HANDSET_BORE_HOLE_D / 2.0, 12.0, (0, 32.0, 15.0), (0, 1, 0))
    h['Console'] = h['Console'].cut(hole_cut).clean()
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
