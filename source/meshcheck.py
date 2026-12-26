import trimesh as t
import numpy as np, json,sys
raw=json.load(open(sys.argv[1])); totals={}; good=True; count=0
for part in raw:
 m=t.Trimesh(vertices=np.asarray(part["vertices"]).reshape(-1,3),faces=np.asarray(part["indices"]).reshape(-1,3))
 good=good and m.is_volume
 count+=len(m.faces)
 if not m.is_volume:print("open",part["name"],m.is_watertight,m.is_winding_consistent,m.volume)
 if part["name"].startswith(("Blade ","Vane ")) and not part["name"].endswith(' 1'):continue
 print(part["name"],"volume mm3",round(m.volume,4),"area mm2",round(m.area,4),"watertight",m.is_watertight,"winding",m.is_winding_consistent)
print("all closed volumes",good,len(raw),count)
# A closed volume can still hide triangles turned inside out on a curved cap.
checked=flips=0
for part in raw:
 if not part['name'].startswith(('Blade ','Vane ')):continue
 p=np.array(part['vertices']).reshape(-1,3)
 faces=np.array(part['indices']).reshape(-1,3)
 r=np.hypot(p[:,0],p[:,1])
 for edge,sign in ((r.min(),-1),(r.max(),1)):
  i=faces[(abs(r[faces]-edge)<1e-4).all(axis=1)]
  a,b,c=p[i].transpose(1,0,2)
  dots=(np.cross(b-a,c-a)[:,:2]*(a+b+c)[:,:2]).sum(axis=1)
  checked+=len(dots)
  flips+=np.count_nonzero(dots*sign<=0)
print('cap triangles',checked,'inverted or collapsed',flips)
if not good or not checked or flips:sys.exit(1)
