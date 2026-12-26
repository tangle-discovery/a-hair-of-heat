"""One-dimensional mean-radius streamline. SI. Run from source with python rainpath.py."""
import math, json, csv
from functools import lru_cache
from pathlib import Path
from math import pi,sqrt,log,exp
import numpy as np
import CoolProp.CoolProp as cp
import reference as ref
from scipy.optimize import brentq
from response import digest
root=Path(__file__).parent
out=root/'rain'
L=json.loads((root/'layout.json').read_text())
GEOM=digest()
P=253.e5
cap=593/253/1.12
A=2*pi*L['radius']*L['blade_height']
U=2*pi*L['radius']*L['rpm']/60
def point(r,eo=.78):
    return ref.matched(lambda d:d['r']-r,[r,1.,1.,1.4,1.5],eo=eo,outside=True)
def inc(d,T):
    # Recalculate burner mass and energy fractions at prescribed turbine inlet
    # and fixed pressure ratio. Oxygen excess work allowed in this inversion.
    z=np.array([d['r'],T/500,*d['x'][2:]])
    def f(v):
        z[2:]=v
        return ref.evaluate(z)[0][[0,1,3]]
    z[2:]=ref.newton(f,z[2:].copy())
    return ref.evaluate(z)[1]
@lru_cache(None)
def model(name):
    st=cp.AbstractState(name,'Oxygen&Water&CarbonDioxide')
    st.specify_phase(cp.iphase_gas)
    return st
liq=cp.AbstractState('HEOS','Water')
liq.specify_phase(cp.iphase_liquid)
sat=cp.AbstractState('HEOS','Water')
def satp(T):
    sat.update(cp.QT_INPUTS,0,T)
    return sat.p()
def logS(st,p,T,X):
    if st=='ideal':return log(X[1]*p/satp(T))
    liq.update(cp.PT_INPUTS,p,T)
    g=model(st)
    g.set_mole_fractions(X)
    g.update(cp.PT_INPUTS,p,T)
    return log(g.fugacity(1)/liq.fugacity(0))
def state(st,p0,T0,flux,ct):
    # Invert stagnation energy and isentropic relation for static state.
    st.update(cp.PT_INPUTS,p0,T0)
    h0,s0=st.hmass(),st.smass()
    p,T=p0,T0
    for k in range(18):
        st.update(cp.PT_INPUTS,p,T)
        rho=st.rhomass()
        cx=flux/rho
        a=(st.hmass()-h0+.5*(cx*cx+ct*ct))
        b=(st.smass()-s0)*T
        if max(abs(a),abs(b))<1e-6:break
        dp=-rho*(a-b)/(1-(cx/st.speed_sound())**2)
        dt=(-b+dp*st.isobaric_expansion_coefficient()*T/rho)/st.cpmass()
        p+=dp;T+=dt
    else: raise ValueError(('static inversion',a,b))
    return p,T,cx,rho,st.cpmass()
def verify():
    ref.exact()
    class Air(ref.Perfect):
        def cpmass(self):return self.cp
        def isobaric_expansion_coefficient(self):return 1/self.T
    for M in [.2,.5,.8]:
        T=500/(1+.2*M*M);p=5.e5*(T/500)**3.5
        v=M*sqrt(1.4*287*T)
        z=state(Air(),5.e5,500,p*v/(287*T),0)
        err=max(abs(a/b-1) for a,b in zip(z,[p,T,v]))
        print('static test',M,err);assert err<.005
def path(d,cold=0.,n=40,swirl=0.):
    # Stator pressure loss and exit swirl are uncertain. Rotor work distributed
    # by smoothstep. Integrate time directly using the calculated axial velocity.
    X=d['Xo']/sum(d['Xo'])
    st=ref.oxygen(X)
    Ti=d['T']*(1-cold)
    Pi=d['Po']*1e5
    dh=ref.expansion(st,Ti,Pi,P,d['eo'])[0]
    st.update(cp.PT_INPUTS,Pi,Ti)
    h=st.hmass()
    ans=[];t=0;T=Ti
    for i in range(n+1):
        f=i/n
        u=min(1,f/.5);v=max(0,2*f-1);u=u*u*(3-2*u);v=v*v*(3-2*v)
        p0=Pi*exp(-log(Pi/P)*(.06*u+.94*v))
        ct=u*(dh/U+swirl)-v*dh/U
        for _ in range(10):
            st.update(cp.PT_INPUTS,p0,T)
            e=(st.hmass()-h+dh*v)/st.cpmass()
            if abs(e)<1.e-7:break
            T-=e
        else:raise ValueError('stream enthalpy')
        p,ts,cx,rho,c=state(st,p0,T,d['mO']*(1-d['leak'])/A,ct)
        if i:t+=.046/n*2/(cx+ans[-1][4])
        ans.append((f,t,p,ts,cx,rho,c,ct,T))
    return np.array(ans)
def write(name,rows):
    with (out/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=[*rows[0],'geometry_sha256']);w.writeheader()
        for row in rows:w.writerow({**row,'geometry_sha256':GEOM})
def prepare():
    verify()
    curve=[]
    for r in np.unique(np.r_[np.arange(1.45,2.22,.02),np.arange(2.25,3.11,.05),cap,1.75,2.82104608251]):
        d=point(r)
        core=ref.core(d)
        curve.append(dict(ratio=r,T_K=d['T'],Tcore_K=core,water=d['Xo'][1],pump_K=d['tm'],within_cap=int(r<=cap+1e-10),residual=max(abs(d['R']))))
    write('power.csv',curve)
    print('computed power',len(curve),flush=True)
    for r in [1.75,1.90,2.0,cap]:
        d=point(r)
        for cold in [0,.05]:
            a=path(d,cold);X=d['Xo']/sum(d['Xo'])
            print('r, cold, Ti, te, p, t, coolant',r,cold,d['T'],a[-1,3],a[-1,2],a[-1,1],d['tm'])
            for m in ['ideal','HEOS','PR']:
                s=[logS(m,p,T,X) for p,T in a[:,2:4]]
                print(m,'peak S',exp(max(s)),a[np.argmax(s),0])
if __name__=='__main__':prepare()
