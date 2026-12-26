"""Generate MULTALL input cards only. No solver or large grid is generated."""
from pathlib import Path
import json,hashlib,sys,contextlib,io
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'stage'))
import stage as s
sizes={'1m':(57,51,22,106),'2m4':(75,63,34,152),'5m6':(102,90,38,191),'12m5':(129,114,55,260)}
s.grids.update(sizes)
def sha(b):return hashlib.sha256(b).hexdigest()
def cards(size,g,r,steps=4000):
    # Preserve stage.py's geometry and all other closure choices.
    cache=[]
    old=s.solve
    try:
        s.solve=lambda name,data:cache.append(data)
        with contextlib.redirect_stdout(io.StringIO()):
            s.wheel('capture',size,steps,g*1.e-6)
    finally:s.solve=old
    a=cache[0].splitlines()
    assert a[8]=='0 0' and a[30]=='0 0 0' and a[36]=='0 0 0 0.8 0.05'
    a[8]='1 0'
    a[36]='0 0.04 10 0.55 0.1'
    if r:
        a[30]='0 0 1'
        a[-3:-3]=['rough','0 0 0 0',f'0 0 {r} {r}']
    i,k,j,n=size
    assert a[16]==f'{i+1} {k+1}'
    start=[v for v,x in enumerate(a) if x=='begin']
    assert len(start)==2
    for v in start:assert int(a[v+6].split()[0])==n+3*j+1
    return '\n'.join(a)+'\n'
def make():
    notes=[]
    for key,size in sizes.items():
        i,k,j,n=size
        cells=2*i*k*(3*j+n)
        nodes=(i+1)*(k+1)*2*(3*j+n+1)
        cost=(293.067218+296.48147)/3600*cells/399168
        d=base/key
        d.mkdir(exist_ok=True)
        hashes={}
        for r in (0,1):
            for g in (240,320):
                name=f'gap{g}-grain{r}.in'
                b=cards(size,g,r).encode('ascii')
                (d/name).write_bytes(b)
                hashes[name]=sha(b)
        notes.append(dict(key=key,grid=size,cells=cells,nodes=nodes,steps=4000,estimated_hours_pair=cost,
                     estimated_hours_pair_scaled_steps=cost*(cells/399168)**(1/3),input_sha256=hashes))
    (base/'cases.json').write_text(json.dumps(dict(origin='calculated extrapolation, unrun',
        stage_script_sha256=sha(Path(s.__file__).read_bytes()),cases=notes),indent=2)+'\n')
if __name__=='__main__':make()
