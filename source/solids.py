"""Full rings and ideal illustrative wheel. Run from anywhere with python solids.py."""
import os,sys,math,json,subprocess,hashlib
from pathlib import Path
from OCP.gp import gp_Pnt,gp_Ax1,gp_Dir,gp_Trsf,gp_Ax2
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire as Wire,BRepBuilderAPI_MakeEdge as Edge,BRepBuilderAPI_MakeFace as Face,BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol,BRepPrimAPI_MakeCylinder
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.GC import GC_MakeArcOfCircle
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.collections import HArray1_gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_Reader,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
import numpy as np
root=Path(__file__).resolve().parent
L=json.loads((root/'layout.json').read_text())
raw=subprocess.check_output(['node',str(root/'profiles.mjs')])
table=json.loads(raw)
axis=gp_Ax1(gp_Pnt(),gp_Dir(0,0,1))
def spin(a,t):
    m=gp_Trsf();m.SetRotation(axis,t)
    return BRepBuilderAPI_Transform(a,m,False).Shape()
def vol(s):
    q=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,q,1e-7)
    return q.Mass()
def count(s):
    n=0;it=TopExp_Explorer(s,TopAbs_SOLID)
    while it.More():it.Next();n+=1
    return n
def overlap(a,b):
    op=BRepAlgoAPI_Common(a,b)
    assert op.IsDone()
    return abs(vol(op.Shape()))
def revolve(obj,scale=1):
    pts=[gp_Pnt(r*scale,0,z+obj['position']['z']) for r,z in obj['geo']['profile']]
    assert len(pts)%5==0
    w=Wire()
    for i in range(0,len(pts),5):
        w.Add(Edge(pts[i-1],pts[i]).Edge())
        w.Add(Edge(GC_MakeArcOfCircle(pts[i],pts[i+2],pts[i+4]).Value()).Edge())
    f=Face(w.Wire()).Face()
    return BRepPrimAPI_MakeRevol(f,axis).Shape()
def foil(obj):
    rows=np.array(obj['geo']['rows']).reshape(-1,56,3)
    hub=1000*(L['radius']-L['blade_height']/2);tip=hub+1000*L['blade_height']
    # Close the loft on planar extensions. Trim them back to the two exact radii.
    cap1=rows[0].copy();cap1[:,0]=hub-1.3
    cap2=rows[-1].copy();cap2[:,0]=tip+.4
    loft=BRepOffsetAPI_ThruSections(True,True,1e-6)
    loft.CheckCompatibility(False)
    for row in [cap1,*rows,cap2]:
        arr=HArray1_gp_Pnt(1,len(row))
        for j,p in enumerate(row):arr.SetValue(j+1,gp_Pnt(*p))
        cv=GeomAPI_Interpolate(arr,True,1e-8);cv.Perform()
        loft.AddWire(Wire(Edge(cv.Curve()).Edge()).Wire())
    loft.Build()
    assert loft.IsDone()
    s=loft.Shape()
    def cylinder(r):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(0,0,-60),gp_Dir(0,0,1)),r,100.).Shape()
    # Offset each trim a few micrometres into the span to avoid tangent boolean degeneracy.
    s=BRepAlgoAPI_Cut(s,cylinder(hub+.003)).Shape()
    return BRepAlgoAPI_Common(s,cylinder(tip-.003)).Shape()
def build():
    out={}
    for n,v in table.items():
        if n.startswith(('Blade ','Vane ')):
            a=foil(v)
        else:
            scale=1+L['datum_gap']/L['seal_radius'] if n in ('Ring','Liner') else 1
            a=revolve(v,scale)
        print(n, count(a), vol(a),BRepCheck_Analyzer(a).IsValid(),flush=True)
        assert count(a)==1 and vol(a)>0 and BRepCheck_Analyzer(a).IsValid(),n
        out[n]=a
    return out
def assembly(a,dest):
    from itertools import combinations
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    import csv
    dest.mkdir(exist_ok=True,parents=True)
    w=TopoDS_Compound();b=BRep_Builder();b.MakeCompound(w)
    def box(part):
        q=Bnd_Box()
        BRepBndLib.AddOptimal_s(part,q,False,False)
        return q
    num=0;original=0;sets={}
    for name,item in a.items():
        n=int({'Blade 1':L['blade_count'],'Vane 1':L['vane_count']}.get(name,1))
        sets[name]=n
        for j in range(n):
            s=spin(item,math.tau*j/n) if j else item
            b.Add(w,s)
            num+=1
        original+=n*vol(item)
    print('assembled',num,original,flush=True)
    # Rotational symmetry covers every blade against every axisymmetric neighbour.
    # Nozzle and rotor profiles have disjoint axial ranges.
    tests=[]
    def check(u,v,p,q,weight):
        i,j=box(p),box(q)
        skip=i.IsOut(j)
        value=0 if skip else overlap(p,q)
        tests.append((u,v,weight,'box' if skip else 'boolean',value))
        if value>1.e-6:print('intersection',u,v,value,flush=True)
    for u,v in combinations(a,2):
        check(u,v,a[u],a[v],sets[u]*sets[v])
        if min(sets[u],sets[v])>1:
            assert box(a[u]).CornerMin().Z()>box(a[v]).CornerMax().Z()
    for u,n in sets.items():
        for j in range(1,1+n//2):
            check(u,u+'+'+str(j),a[u],spin(a[u],math.tau*j/n),n if j*2!=n else n//2)
    pairs=sum(k[2] for k in tests)
    assert pairs==num*(num-1)//2
    with (dest/'contacts.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['a','b','multiplicity','check','overlap_mm3'])
        writer.writerows(tests)
    print('pairs',pairs,'max',max(t[-1] for t in tests),flush=True)
    filepath=str(dest/'stage.step')
    step=STEPControl_Writer()
    assert step.Transfer(w,STEPControl_AsIs)==IFSelect_RetDone
    assert step.Write(filepath)==IFSelect_RetDone
    reader=STEPControl_Reader()
    assert reader.ReadFile(filepath)==IFSelect_RetDone
    reader.TransferRoots()
    back=reader.OneShape()
    # Re-check shared shapes once after STEP serialisation.
    ex=TopExp_Explorer(back,TopAbs_SOLID);valid=0
    while ex.More():
        valid+=int(BRepCheck_Analyzer(ex.Current()).IsValid());ex.Next()
    result=dict(solids=num,imported=count(back),valid=valid,volume_mm3=original,roundtrip_mm3=vol(back),pairs=pairs,
                worst_mm3=max(t[-1] for t in tests),total_mm3=sum(t[2]*t[-1] for t in tests),
                geometry_sha256=hashlib.sha256((root/'layout.json').read_bytes()+(root/'stage.json').read_bytes()).hexdigest(),
                profiles_sha256=hashlib.sha256(raw).hexdigest(),step_sha256=hashlib.sha256(Path(filepath).read_bytes()).hexdigest())
    print(result,flush=True)
    (dest/'solids.json').write_text(json.dumps(result,indent=2))
    assert valid==num==count(back) and result['total_mm3']<1 and abs(result['roundtrip_mm3']/original-1)<.0001
if __name__=='__main__':
    assembly(build(),Path(sys.argv[1]) if len(sys.argv)>1 else root/'geometry')
