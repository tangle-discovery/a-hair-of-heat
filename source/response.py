"""Eliminate both burner balances, fuel work and flow constraint offline.
Tabulate the remaining oxygen work equation in terms of required efficiency."""
import reference as m, json, hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).parent
def digest():
    return hashlib.sha256(b''.join((root/f).read_bytes() for f in ['layout.json','stage.json'])).hexdigest()
def run():
    m.exact()
    Ap=m.area(m.parent())
    x=m.ratio()[1]['x']
    response={'geometry':digest(),'layout':json.loads((root/'layout.json').read_text()),'stage':json.loads((root/'stage.json').read_text())}
    for name,fun in [('redrawn',lambda d:d['r']-1.75),('parent',lambda d:m.area(d)/Ap-1),('partial',lambda d:m.partial(d)/100),('dew',m.fog)]:
        data=[]
        base=m.matched(fun,x)
        print(name,base['T'],flush=True)
        corner=name in ("partial","dew")
        for loss in (np.arange(-.02,.0201,.005) if corner else np.arange(-.04,.1201,.01)):
            d=m.matched(fun,base['x'],eo=.78-loss)
            data.append([d['T'],float(loss),d['r'],d['mO'],d['Eo'][2],d['Eo'][0]/d['eo']/.985])
        z=np.array(data)
        cf=np.polynomial.polynomial.polyfit((z[:,0]-base['T'])/50,z[:,1],4 if corner else 6)
        cf[0]=0
        err=[]
        for loss in ([-.016,-.012,-.006,.002,.009,.014,.017] if corner else [-.034,-.015,.005,.013,.035,.055,.087,.113]):
            d=m.matched(fun,base['x'],eo=.78-loss)
            t=0.
            for _ in range(10):t-=(np.polynomial.polynomial.polyval(t,cf)-loss)/np.polynomial.polynomial.polyval(t,np.polynomial.polynomial.polyder(cf))
            err.append(50*t+base['T']-d['T'])
        print('max off-grid error K',max(map(abs,err)),flush=True)
        response[name]=dict(data=data,center=base['T'],cf=cf.tolist(),check=err)
    (root/'response.json').write_text(json.dumps(response,indent=1))
if __name__=='__main__':run()
