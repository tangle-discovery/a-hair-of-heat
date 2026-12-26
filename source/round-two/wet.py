"""Read dry trajectories in SI. Transport moments along each path separately."""
import time
start=time.process_time()
from pathlib import Path
import sys,csv,hashlib,json
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
import moments as m
import numpy as np
columns=['time_s','p_Pa','T_K','density_kg_m3','cp_J_kgK']
def example():
    d=m.point(m.cap)
    X=m.Xnorm(d)
    for cold in [0.,.05]:
        path=m.path(d,cold,64)[:,[1,2,3,5,6]]
        name='cold' if cold else 'mean'
        file=base/(name+'.csv')
        np.savetxt(file,path,fmt='%.17g',delimiter=',',header=','.join(columns),comments='')
        (base/(name+'.json')).write_text(json.dumps(dict(origin='calculated mean-radius example from rainpath.py',cold_fraction=cold,
            geometry_sha256=m.GEOM,mole_fraction_O2_H2O_CO2=X.tolist(),file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest()),indent=2)+'\n')
def compute(file):
    meta=json.loads(file.read_text())
    path=file.parent/meta['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
    X=np.asarray(meta['mole_fraction_O2_H2O_CO2'])
    assert len(X)==3 and (X>0).all() and abs(X.sum()-1)<1e-7
    assert path.read_text().splitlines()[0]==','.join(columns)
    a=np.loadtxt(path,skiprows=1,delimiter=',')
    assert a.shape[1]==5 and (a[:,1:]>0).all() and (np.diff(a[:,0])>0).all()
    ls=[m.logS('HEOS',p,t,X) for p,t in a[:,1:3]]
    source=m.PchipInterpolator(a[:,0],np.column_stack([a,ls]))
    result=[]
    for n in [1280,2560]:
        samples=source(np.linspace(a[0,0],a[-1,0],n+1))
        for fac in [.9,1.,1.1]:
            tic=time.process_time()
            z,_=m.moments(samples,m.massfrac(X),scale=fac)
            result.append(dict(geometry_sha256=meta['geometry_sha256'],path_sha256=meta['sha256'],time_steps=n,tension_scale=fac,**z))
            print(file.name,n,fac,z['peak'],z['first_Pa'],'CPU s',round(time.process_time()-tic,5))
    with file.with_suffix('.wet.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=result[0]);w.writeheader();w.writerows(result)
    return result[-2]
if __name__=='__main__':
    if sys.argv[1:]==['--check']:
        example()
        expected=list(csv.DictReader((base.parent/'rain/kinetic_grid.csv').open()))
        for tag,k in [('mean',3),('cold',7)]:
            v=compute(base/(tag+'.json'))
            assert abs(v['peak']/float(expected[k]['peak'])-1)<1.e-5
    else:
        for x in sys.argv[1:]:compute(Path(x))
    print('CPU s with imports',time.process_time()-start)
