"""Pure oxygen comparison. Pump work follows the liquid isentrope at each inlet."""
import CoolProp.CoolProp as CP, numpy as np, json, pathlib
from scipy.optimize import brentq, root
L=json.loads(pathlib.Path(__file__).with_name('layout.json').read_text())
O=CP.AbstractState('HEOS','Oxygen')
def state(P,T):
    O.update(CP.PT_INPUTS,P,T)
    return O.hmass(),O.smass()
def expand(P,T,p,eta):
    h,s=state(P,T)
    O.update(CP.PSmass_INPUTS,p,s)
    w=eta*(h-O.hmass())
    O.update(CP.HmassP_INPUTS,h-w,p)
    return w,O.T()
def rd():
    w,_=expand(50.9e6,772,50.9e6/1.94,.79)
    cp=1050
    return 1672*w/1e6, 1672*.79*cp*772*(1-1.94**(-259.84/cp))/1e6
def data(r,T,eta=.78,b=20,res=.10):
    a,t=expand(8e5,90,b*1e5,1/.45)
    p=r*253e5*1.12
    c,t=expand(b*1e5,t,p,1/.78)
    k=expand(p,t,max(p,459e5*1.12),1/.78)[0]
    shaft=-379.5*(a+c+.04*k)*(1+res)
    w,te=expand(253e5*r,T,253e5,eta)
    return (363*.985*w-shaft)/1e6,te
def temp(r,**k):return brentq(lambda t:data(r,t,**k)[0],400,1050)
def corner(eta=.78):
    dew=CP.PropsSI('T','P',.045*253e5,'Q',0,'Water')
    def f(x):
        p,t=data(*x,eta=eta)
        return p,t-dew
    x=root(f,[1.9,520])
    assert x.success
    return x.x
if __name__=='__main__':
    print('RD MW real and ideal',rd())
    for b in (8,20,40):
        print('bar',b,'K',temp(1.75,b=b),'no reserve',temp(1.75,b=b,res=0))
    r,t=corner()
    print('dry intersection',r,t,'+point',corner(.79),'fixed gain',t-temp(r,eta=.79))
    print('pump cap ratio',593/1.12/253)
