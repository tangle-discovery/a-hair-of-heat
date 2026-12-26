"""Post-opening fit. Never overwrite the original predictions."""
from pathlib import Path
from math import sin,cos,tan,sqrt,pi,radians,degrees,atan,log
import numpy as np, json,csv
from scipy.optimize import brentq
root=Path(__file__).parent
obs=json.loads((root/'blind/observed.json').read_text())
old=json.loads((root/'blind/forecast.json').read_text())
def key(d):return (d['group'],*d['case'],d['name'])
seen={key(i):i['observed'] for i in obs if i['observed'] is not None}
orig={key(i):i['forecast'] for i in old}
def get(group,n,r,name='flow'):return seen[group,n,r,name]
def flux(r):
    # perfect gas total-to-static mass flux (kg/m²/s) at equivalent inlet
    z=max(1/r,(2/2.4)**3.5)
    return 101300/sqrt(287.05*288.15)*sqrt(7*(z**(2/1.4)-z**(2.4/1.4)))
def fitflow(n,r,ref=1.207,r0=1.818):
    x=flux(r)/flux(r0)
    return ref*x*(1+coeff[0]*(1-n)+coeff[1]*(1-n)*max(0,1-x))
def fiteta(n,r,ref=87.1,r0=1.818):
    x=n*sqrt((1-r0**(-2/7))/(1-r**(-2/7)))
    return ref*(1-(ec[0] if x<1 else ec[1])*(x-1)**2)
def old_seal(g,r):
    return orig['seal',g,r,'flow']
def fitseal(g,r,n=4,pitch=2.79):
    c=g/pitch
    mu=1/sqrt(1-(n-1)/n*c/(c+.02))
    k=ks[0]+ks[1]*log(c/.09)
    return k*mu*sqrt((1-r**-2)/(n+log(r))/287.05)
def ls(x,y):
    x=np.array(x)
    return np.linalg.lstsq(x,np.array(y),rcond=None)[0]
def calibrate():
    pts=[(n,r) for group,n,r,q in seen if group=='untwisted' and q=='flow']
    seals=[(g,r) for group,g,r,q in seen if group=='seal']
    X=[];Y=[];E=[];F=[]
    for n,r in pts:
        x=flux(r)/flux(1.818)
        X.append([1-n,(1-n)*max(0,1-x)])
        Y.append(get('untwisted',n,r)/(1.207*x)-1)
        b=n*sqrt((1-1.818**(-2/7))/(1-r**(-2/7)))-1
        E.append([min(0,b)**2,max(0,b)**2])
        F.append(1-get('untwisted',n,r,'efficiency')/87.1)
    ks=ls([[1,log(g/2.79/.09)] for g,r in seals],[.65*get('seal',g,r)/old_seal(g,r) for g,r in seals])
    return ls(X,Y),ls(E,F),ks,pts,seals
coeff,ec,ks,pts,seals=calibrate()
def exit_probe(n,r):
    a=radians(get('untwisted',n,r,'angle'))
    eta=get('untwisted',n,r,'efficiency')/100
    m=get('untwisted',n,r)
    u=n*152.4; A=pi*.23495*.01905
    T=288.15*(1-eta*(1-r**(-2/7)))
    def test(M):
        return A*101300/r*sqrt(1.4/(287*T))*cos(a)*M/(1+.2*M*M)**3-m
    if test(1)<0:return None,None
    M=brentq(test,0,1)
    v=M*sqrt(1.4*287*T/(1+.2*M*M))
    return M,degrees(atan((v*sin(a)-u)/(v*cos(a))))
def diagnosis():
    print('speed, efficiency, seal constants',coeff,ec,ks)
    for n,r in pts:
        print(n,r,'exit',exit_probe(n,r))
    rows=[]
    def row(group,n,r,name,pred,fit):
        measured=get(group,n,r,name)
        initial=orig[group,n,r,name]
        norm=100/measured if name=='flow' else 1
        rows.append([group,n,r,name,measured,initial,pred,fit,norm*(initial-measured),norm*(pred-measured),norm*(fit-measured)])
    for group in ['untwisted','twisted']:
        for n,r in pts:
            row(group,n,r,'flow',1.207*flux(r)/flux(1.818),fitflow(n,r))
            row(group,n,r,'efficiency',orig[group,n,r,'efficiency'],fiteta(n,r,88 if group=='twisted' else 87.1))
    for g,r in seals:
        row('seal',g,r,'flow',old_seal(g,r),fitseal(g,r))
    for group in ['untwisted','twisted','seal']:
        for name in ['flow','efficiency']:
            subset=[s for s in rows if s[0]==group and s[3]==name]
            if not subset:continue
            print(group,name,'old, nozzle only, fit RMS',np.sqrt(np.mean(np.array([s[-3:] for s in subset])**2,axis=0)))
    with (root/'blind/refit.csv').open('w') as f:
        w=csv.writer(f);w.writerow('group,speed_or_gap_mm,ratio,quantity,observed,original,nozzle_only,fit,error_original,error_nozzle,error_fit'.split(','))
        w.writerows(rows)
if __name__=='__main__':diagnosis()
