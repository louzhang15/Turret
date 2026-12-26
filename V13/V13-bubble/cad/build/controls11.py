"""V13 handheld controls and captive magnetic key. Lengths in mm.

V13-rev (FIX-02): Thickened dock front wall between TO-92 Hall sensor pocket
and magnetic reload key from 0.80 mm (2 perimeters) to 1.20 mm (3 full walls
on 0.4 mm nozzle). Seated magnet-to-sensor-face gap moves 2.70 -> 3.10 mm
(~1233 G surface / ~981 G die vs A1101EUA-T B_OP <= 175 G, >5.6x margin).
"""
import cadquery as cq

KEY_MAGNET_FRONT_WALL = 1.40    # Blind key wall in front of 6x3 N52 magnet
DOCK_HALL_FRONT_WALL = 1.20     # Thickened from 0.80 mm (was pocket x_end 118.7)
DOCK_BOSS_X_END = 119.50
DOCK_HALL_POCKET_X0 = 111.00
DOCK_HALL_THICKNESS = 1.70
DOCK_HALL_WIDTH = 4.20
DOCK_HALL_HEIGHT = 3.40
DOCK_HALL_POCKET_X1 = DOCK_BOSS_X_END - DOCK_HALL_FRONT_WALL  # 118.30 mm

def box(x,y,z,a,b,c):
    return cq.Solid.makeBox(a,b,c,(x,y,z))

def rod(x,end,r,y=0):
    return cq.Solid.makeCylinder(r,end-x,(x,y,-60),(1,0,0))

def apply(d,h):
    # Add interior bosses instead of cutting through the shell at its thinnest.
    for y in (-30,30):
        pad=rod(99,104,5,y).cut(rod(98,105,1.75,y))
        d['pan_housing']=d['pan_housing'].fuse(pad).clean()
    # V13-bubble: Widen dock carrier window slightly (y=-20..+20, z=-68.2..-51.8)
    # so replaceable SENS-M-10/TO-92 carriers & M3 bolts clear pan_housing wall cleanly
    # while leaving >=5 mm intact around dock-mounting bosses at y=+/-30 (r=5 -> +/-25).
    d['pan_housing']=d['pan_housing'].cut(box(100.0,-20.0,-68.2,13.5,40.0,16.4)).clean()
    # Key rear bore leads into a blind pocket behind a 1.4 mm printed face.
    key=d['Reload_key'].fuse(rod(120,126,7.7)).cut(rod(120+KEY_MAGNET_FRONT_WALL,127,3.3))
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
    d['hw_key_magnet']=rod(120+KEY_MAGNET_FRONT_WALL,123+KEY_MAGNET_FRONT_WALL,3)
    # V13-bubble: Standardized replaceable Hall carrier socket on dock -X face (X=112.0).
    # Widened opening (15.0 x 11.0 mm) accepts BOTH SENS-M-10 (32x14x10 nominal) and TO-92
    # carriers while preserving the exact 1.20 mm blind front wall (X=118.30..119.50).
    d['dock']=d['dock'].fuse(rod(112,DOCK_BOSS_X_END,6)).cut(
        box(DOCK_HALL_POCKET_X0,-7.5,-65.5,DOCK_HALL_POCKET_X1-DOCK_HALL_POCKET_X0,15.0,11.0))
    # 2x M3 carrier mounting pilot holes at (x=112.0, y=+/-15.0, z=-60.0), 5.5 mm deep (blind)
    for y in (-15.0, 15.0):
        d['dock']=d['dock'].cut(cq.Solid.makeCylinder(1.45, 5.5, (111.8, y, -60.0), (1,0,0)))
    d['dock']=d['dock'].clean()
    d['hw_key_hall']=box(DOCK_HALL_POCKET_X1-DOCK_HALL_THICKNESS,-DOCK_HALL_WIDTH/2,-60-DOCK_HALL_HEIGHT/2,
                         DOCK_HALL_THICKNESS,DOCK_HALL_WIDTH,DOCK_HALL_HEIGHT)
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

