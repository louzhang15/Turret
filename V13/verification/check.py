"""Camera-only V13 geometry regression. Run using Python without -O."""
import pathlib, numpy as np, manifold3d as m
M=m.Manifold
if not __debug__:
 raise RuntimeError("Assertions disabled")
root=pathlib.Path(__file__).resolve().parent
d={}
for k,v in np.load(root/"assembly.npz").items():
 pts,i=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
 b=M(m.Mesh(pts,i.reshape(-1,3).astype('uint32')))
 d[k]=b
 assert str(b.status())=="No error" and len(b.decompose())==1,k
baseline={'base_plate','bearing_cover','Frame_L','Frame_R','head','head_back','hw_608','hw_NSK_6810','hw_m8_bolt','hw_mg90s','hw_nema17','hw_shaft','hw_webcam','motor_bracket','Nut_L','Nut_R','pan_gear','pan_housing','pinion','servo_cover','Shoe_L','Shoe_R','Spindle_L','Spindle_R','Table_reference','hw_led','led_bezel','turntable2','yoke'}
assert baseline <= d.keys(),baseline-d.keys()
fixed=sorted(d.keys()-baseline-{'camera_carrier'})
assert set(fixed)=={'dock','Reload_key','hw_key_hall','hw_key_magnet','key_cap','hw_fuse','hw_perfboard','hw_nano','hw_tmc','hw_regulator','hw_grommet','hw_hall_route'},fixed
print("Additional stationary parts",fixed)
def hit(a,b):
 return round((a^b).volume(),5)
import itertools
for a,b in itertools.combinations(d,2):
 v=hit(d[a],d[b])
 assert not (v>.001),(a,b,v)
print("solids",len(d),"static pairs",len(d)*(len(d)-1)//2)
for side,x in [('R',98),('L',-98)]:
 seat=d['base_plate'].slice(-88.001)^m.CrossSection.square([40,40],True).translate([x,-90])
 jaw=d['Frame_'+side].slice(-87.999)
 coverage=(seat^jaw).area()/seat.area()
 print("seat",side,"area mm2",round(seat.area(),2),"coverage %",round(100*coverage,4))
 assert coverage>.999

for k in ['head','head_back','hw_webcam','camera_carrier','hw_led','led_bezel']:
 for a in range(-30,61):
  rot=d[k].translate([0,0,-108]).rotate([a,0,0]).translate([0,0,108])
  for t in ['yoke','turntable2','bearing_cover','servo_cover','hw_mg90s','pan_housing','hw_m8_bolt','hw_608']+fixed:
   v=hit(rot,d[t])
   assert not (v>.01),(a,k,t,v)
  if a in [-30,0,60]:print(k,a,rot.bounding_box())
for k in ['pan_gear','turntable2','yoke','pan_housing','base_plate','motor_bracket']:
 for x,y in [(0,0),(-4,0),(4,0)]:
  plug=M.cube([16,8,65],True).translate([x,y,0])
  assert hit(plug,d[k])<.001,(k,x)
print('Tilt and hub gauges passed')
checks=0;bad=[]
for a in range(-170,171,5):
 for k in ["yoke","turntable2","pan_gear","bearing_cover","servo_cover"]:
  s=d[k].rotate([0,0,a])
  for t in ["pan_housing","hw_NSK_6810","motor_bracket","hw_nema17","Frame_R","Frame_L","base_plate"]+fixed:
   v=hit(s,d[t]);checks+=1
   if v>.01:bad.append((a,k,t,v))
print("Pan comparisons, violations and sample",checks,len(bad),bad[:3]);assert not bad
for a in np.linspace(0,6,121):
 p=d["pinion"].translate([0,37.8,0]).rotate([0,0,-4*a]).translate([0,-37.8,0])
 v=hit(p,d["pan_gear"].rotate([0,0,a]))
 assert not (v>.01),('gear',a,v)
print("gear finished")
for side,x in [('R',98),('L',-98)]:
 f,n,p,s=[d[name+'_'+side] for name in ['Frame','Nut','Shoe','Spindle']]
 for thick in range(15,51):
  delta=25-thick
  screw=s.translate([-x,90,0]).rotate([0,0,delta*90]).translate([x,-90,delta])
  pad=p.translate([0,0,delta])
  t=M.cube([362,260,thick],True).translate([0,15,-100-thick/2])
  for label,a,b in [('thread',screw,n),('knob',screw,f),('shoe',screw,pad),('nut',n,pad),('frame',f,pad),('table',f,t),('surface',t,pad),('screw',screw,t)]:
   v=hit(a,b)
   assert not (v>.01),('fail',side,thick,label,v)
 print('Table 15-50 mm passed',side)
for side,x in [('R',98),('L',-98)]:
 n,s=d['Nut_'+side],d['Spindle_'+side]
 vals=[]
 for dz in np.arange(-28,10.001,.25):
  sc=s.translate([-x,90,0]).rotate([0,0,dz*90]).translate([x,-90,dz])
  vals.append(hit(n,sc))
 print("Thread side, samples, maximum intersection mm3",side,len(vals),max(vals));assert max(vals)<.001
r=np.zeros(3);total=0
for k in ["head","head_back","hw_webcam","camera_carrier","hw_led","led_bezel"]:
 mesh=d[k].to_mesh()
 t=mesh.vert_properties[mesh.tri_verts].astype(float)-[0,0,108]
 w=np.linalg.det(t)/6
 center=(t.sum(1)*w[:,None]).sum(0)/4/w.sum()
 mass=15 if k=="hw_webcam" else w.sum()*.00127*(1 if k=="head_back" else .6)
 if k=='hw_led':mass=3 # LED, screws and joints as a lumped allowance
 if k=='led_bezel':mass=w.sum()*.00127
 total+=mass;r+=mass*center
 print(k,center,mass)
total+=5; r+=5*np.array([0,72,-7]) # wire allowance
assert 1.8/(np.linalg.norm(r[1:])/10000+.56)>1.8
print("Mass g, CG mm, static kgf cm, assumed stall/demand",total,r/total,np.linalg.norm(r[1:])/10000,1.8/(np.linalg.norm(r[1:])/10000+.56))
for a in [45,135,225,315]:
 tool=M.cylinder(6,1.65).translate([102,0,-100]).rotate([0,0,a])
 assert hit(tool,d["base_plate"])<.001,a
def tube(points):
 balls=[M.sphere(2,24).translate(p) for p in points]
 return M.batch_boolean([M.batch_hull([a,b]) for a,b in zip(balls,balls[1:])],m.OpType.Add)
path=[(-75,-20,28),(-64,-20,28)]
a=np.arccos(1-7/40)
for t in np.linspace(0,a,13)[1:]:path.append((-64+20*np.sin(t),-20,8+20*np.cos(t)))
x,y,z=path[-1]
for t in np.linspace(a,0,13)[1:]:path.append((x+20*(np.sin(a)-np.sin(t)),y,z+20*(np.cos(a)-np.cos(t))))
path.append((-38,-20,21))
a=np.arcsin(20/38)
for t in np.linspace(0,a,13)[1:]:path.append((-38+20*np.sin(t),-20*np.cos(t),21))
for t in np.linspace(0,np.pi/2,33):path.append((-(16-20*np.sin(t))*np.cos(a),-(16-20*np.sin(t))*np.sin(a),1+20*np.cos(t)))
path.append((path[-1][0],path[-1][1],-32))
w=tube(path)
print("wire",[(k,hit(w,b)) for k,b in d.items() if hit(w,b)>.001])
for a in range(-30,61):
 h=d['head'].translate([0,0,-108]).rotate([a,0,0]).translate([0,0,108])
 assert hit(w,h)<.001,a
print("wire USB cable clearance",hit(w,M.cylinder(85,2.5,2.5,32).translate([-6,3,-40])))
for b in [M.cube([16,60,8],True).translate([-49,-99,-82]),M.cube([16,8,80],True).translate([0,0,0]),M.cube([16,45,8],True).translate([0,-54,130]),M.cube([10,8,6],True).translate([-68,-20,28])]:
 assert all(hit(b,v)<=.01 for v in d.values()),b.bounding_box()
print('M8 stack',hit(d["hw_m8_bolt"],d["head"]))
np.savetxt(root/'servo-path-mm.csv',path,delimiter=',',header='X_mm,Y_mm,Z_mm',comments='',fmt='%.4f')
for side in ["R","L"]:
 f=d["Frame_"+side]
 for offset in range(96):
  part=f.translate([0,-offset,10])
  for k in ["base_plate","pan_housing"]+fixed:
   assert hit(part,d[k])<.001,(offset,k)
 for z in np.linspace(0,10,21):
  assert hit(f.translate([0,0,z]),d['base_plate'])<.001
 for z in range(35):
  assert hit(f,d["Nut_"+side].translate([0,0,z]))<.001
 print("frame housing gap",side,f.min_gap(d["pan_housing"],4))
for a in range(-30,61,5):
 b=M.cube([16,45,8],True).translate([0,-54,22]).rotate([a,0,0]).translate([0,0,108])
 assert all(hit(b,v)<.001 for k,v in d.items() if k not in ['head','head_back','hw_webcam','camera_carrier','hw_led','led_bezel'])
for z in [98,118]:
 assert hit(d["head"],M.cylinder(5,.84,.84,80).rotate([0,90,0]).translate([-59,0,z]))<.0001
print("wire to yoke",w.min_gap(d["yoke"],2))
# Extract the separate key and attached dummy plug along their common X axis.
for dx in np.arange(0,80.1,1):
 for item in ['Reload_key','key_cap','hw_key_magnet']:
  part=d[item].translate([float(dx),0,0])
  for name,other in d.items():
   if name in ['Reload_key','key_cap','hw_key_magnet']:continue
   volume=hit(part,other)
   assert volume<.001,(dx,item,name,volume)
print("Key extraction 0-80 mm passed")
assert all(hit(w,b)<.001 for b in d.values())
assert hit(w,M.cylinder(85,2.5,2.5,32).translate([-6,3,-40]))<.001
assert hit(d["hw_m8_bolt"],d["head"])<.001
print("All assertions passed")




