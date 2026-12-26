"""Power and fog limits in the same mean-radius geometry."""
from moments import *
def read(name):
    return list(csv.DictReader((out/name).open()))
def crossing():
    rows=[]
    for cold in (0.,.05):
        for scale in (.95,1.,1.05):
            def f(r):
                k=trial(point(r),cold,1280,scale,npath=32)[0]
                return max(-18,log(max(k['peak'],1.e-60)/1.e-6))
            r=cap if f(cap)<0 else brentq(f,1.83,cap,xtol=1e-6)
            d=point(r)
            z=dict(cold=cold,sigma_scale=scale,ratio=r,T_K=d['T'],boundary='cap' if r==cap else 'delay',**trial(d,cold,1280,scale,npath=32)[0])
            print(z,flush=True);rows.append(z)
    write('delayed_min.csv',rows)
def lines():
    rows=[]
    for row in read('lines.csv'):
        r=float(row['ratio'])
        if r<1.6 or r>cap:continue
        d=point(r)
        z=dict(ratio=r)
        for cold in [.05,0.]:
            def f(T):
                k=trial(inc(d,T),cold,640,npath=16)[0]
                return max(-16,log(max(k['peak'],1.e-60)/1.e-6))
            T=float(row['HEOS_cold' if cold else 'HEOS'])
            z['streak' if cold else 'mean']=brentq(f,T-65,T-5,xtol=.01)
        rows.append(z);write('delayed.csv',rows);print(z,flush=True)
def walls():
    rows=[]
    for g in [0,.05,.1,.15,.25,.4]:
        for tag in ['HEOS','ideal','PR']:
            f=lambda r:potential(tag,point(r),.05,g)
            r=cap if f(cap)<=0 else brentq(f,1.45,cap,xtol=1e-6)
            d=point(r)
            z=dict(conductance_ratio=g,model=tag,ratio=r,power_K=d['T'],wall_binds=int(r<cap))
            rows.append(z)
        write('drywall.csv',rows)
        print(rows[-3:],flush=True)
if __name__=='__main__':
    crossing()
    lines()
    walls()
