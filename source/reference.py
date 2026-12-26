"""B reference. Python 3, NumPy, SciPy, Cantera and CoolProp."""
import os
for name in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[name] = '1'
from time import process_time, perf_counter
start, wall = process_time(), perf_counter()
import numpy as np
from numpy.linalg import norm, solve, svd
import scipy
from functools import lru_cache
import cantera as ct
import CoolProp.CoolProp as CP
import CoolProp

def jac(fun, x, h=2e-5):
    return np.column_stack([(fun(x+d)-fun(x-d))/(2*h) for d in h*np.eye(len(x))])

def newton(fun, x, tol=2e-9):
    x = np.array(x, float)
    for i in range(25):
        y = fun(x)
        if norm(y,np.inf)<tol:
            return x
        p = solve(jac(fun,x),-y)
        for k in range(16):
            z = x+p/2**k
            try:
                if norm(fun(z)) < norm(y)*(1-1e-4/2**k):
                    x=z
                    break
            except (ValueError,ct.CanteraError):
                continue
        else:
            raise ValueError(('line search', x, y))
    raise ValueError(('iteration limit', x, y))

def arc(fun, x, direction, ds):
    """Correct on the hyperplane normal to the oriented null vector."""
    while True:
        t=svd(jac(fun,x))[2][-1]
        if t@direction < 0:
            t=-t
        yield x,t
        pred=x+ds*t
        x=newton(lambda z: np.r_[fun(z),t@(z-pred)],pred)
        direction=t

# SI thermodynamic states inside the property routines.
gas = ct.Solution('gri30.yaml')
@lru_cache(None)
def heos(names):
    st=CP.AbstractState('HEOS','&'.join(names))
    st.specify_phase(CP.iphase_gas)
    return st

def expansion(state,T,pin,pout,eta):
    st=state
    st.update(CP.PT_INPUTS,pin,T)
    H,S,D=st.hmass(),st.smass(),st.rhomass()
    def Tsolve(temp,target,iso):
        for _ in range(14):
            st.update(CP.PT_INPUTS,pout,temp)
            if iso:
                err=(st.smass()-target)*temp/st.cpmass()
            else:
                err=(st.hmass()-target)/st.cpmass()
            if abs(err)<1.e-9:
                return temp
            temp-=err
        raise ValueError(('HEOS temperature inversion',temp,err))
    tss=Tsolve(T,S,True)
    dhs=H-st.hmass()
    dh=eta*dhs
    tout=Tsolve(T+eta*(tss-T),H-dh,False)
    return dh,tout,D,st.rhomass(),tss

BAR=1.e5
@lru_cache(None)
def liquid(fluid):
    return CP.AbstractState('HEOS',fluid)

@lru_cache(512)
def pump(fluid,T0,p0,p1,eta):
    s=liquid(fluid)
    s.specify_phase(CP.iphase_liquid)
    s.update(CP.PT_INPUTS,p0*BAR,T0)
    h0=s.hmass()
    s0=s.smass()
    T=T0
    for iso in [True,False]:
        for _ in range(10):
            s.update(CP.PT_INPUTS,p1*BAR,T)
            err=(s.smass()-s0)*T if iso else s.hmass()-h0-w
            if abs(err)<1.e-6:
                break
            T-=err/s.cpmass()
        else:
            raise ValueError(('pump inversion',fluid,p1,err))
        if iso:
            w=(s.hmass()-h0)/eta
    return w,s.T()

@lru_cache(None)
def inlet(fluid,species,T,p):
    s=liquid(fluid)
    s.unspecify_phase()
    gas.TPX=298.15,ct.one_atm,{species:1}
    s.update(CP.PT_INPUTS,ct.one_atm,298.15)
    ref=gas.h-s.hmass_idealgas()
    s.update(CP.PT_INPUTS,p*BAR,T)
    return s.hmass()+ref

species_map=dict(O2='Oxygen',H2O='Water',CO2='CarbonDioxide',CO='CarbonMonoxide',
                 CH4='Methane',H2='Hydrogen',C2H6='Ethane')
@lru_cache(2048)
def burner(T,p,of,ox,eta):
    gas.TPY=T,p*BAR,dict(O2=of,CH4=1.)
    gas.equilibrate("TP",rtol=1e-11)
    keep=('O2','H2O','CO2') if ox else ('CH4','H2O','CO2','CO','H2','C2H6')
    x=gas[keep].X
    s=heos(tuple(species_map[k] for k in keep))
    s.set_mole_fractions(x/x.sum())
    s.update(CP.PT_INPUTS,p*BAR,T)
    h=gas.h+s.hmass()-s.hmass_idealgas()
    return h,expansion(s,T,p*BAR,253.*BAR,eta),x,1-x.sum()

O,F=485*3.6/4.6,485/4.6
# review/layout.md. Only the jacket term is added as heat.
# x = [pressure ratio O, T O/500 K, F to O/4 kg/s, O to F/15 kg/s, ratio F].
# A,B shaft power available. C,D demand including spare. Pressures in bar.
def evaluate(x,eo=.78,ep=.78,leak=.015,res=.1,jacket=4.e5,boost=20,parent=False,boost_eta=.45):
    r,t,a,b,rf=x
    T,xf,xo=t*500,a*4,b*15
    Po,Pf=253*r,253*rf
    Pm=593. if parent else 1.12*Po
    Pk=max(Pm,1.12*Pf)
    Ppump=1.12*max(Po,Pf)
    wb,tb=pump('Oxygen',90,8,boost,boost_eta) if boost>8 else (0.,90.)
    wo,tm=pump('Oxygen',tb,boost,Pm,ep)
    wk,tk=pump('Oxygen',tm,Pm,Pk,.78) if Pk>Pm else (0.,tm)
    wf,tf=pump('Methane',111,8,Ppump,.78)
    ho=inlet('Oxygen','O2',90,8)+wb+wo
    hf=inlet('Methane','CH4',111,8)+wf
    mO,mF=O-xo+xf,F-xf+xo
    hO,Eo,Xo,missO=burner(T,Po,(O-xo)/xf,True,eo*(1-leak))
    hF,Ef,Xf,missF=burner(875.,Pf,xo/(F-xf),False,.78*(1-.015))
    A=mO*Eo[0]
    B=mF*Ef[0]
    C=(O*(wb+wo)+xo*wk)*(1+res)
    D=F*wf*(1+res)
    R=np.array([(mO*hO-(O-xo)*ho-xf*hf)/1e8,
                (mF*hF-(F-xf)*(hf+jacket)-xo*(ho+wk))/1e8,
                (A-C)/20.e6,(B-D)/20.e6])
    return R,locals()

def ratio(r=1.75):
    f=lambda z: evaluate(np.r_[r,z])[0]
    x=newton(f,[1.,1.,1.,1.5])
    return evaluate(np.r_[r,x])

def parent(boost=8):
    v=np.array([421/253,1.6,1.,1.,459/253])
    def state(y):
        v[2:4]=y
        return evaluate(v.copy(),parent=True,boost=boost)
    return state(newton(lambda y:state(y)[0][:2],v[2:4]))[1]

def nozzle(st,T,p,pback):
    """Frozen sonic or subsonic isentropic flux, Pa, K."""
    st.update(CP.PT_INPUTS,p,T)
    H,S=st.hmass(),st.smass()
    def eq(z):
        st.update(CP.PT_INPUTS,p*z[0],T*z[1])
        return np.array([(st.smass()-S)/1000,
                         (st.hmass()+.5*st.speed_sound()**2-H)/1e5])
    pi,tau=newton(eq,[.5,.82])
    if pback/p>pi:
        newton(lambda z:eq([pback/p,z[0]])[:1],[tau])
    return st.rhomass()*np.sqrt(2*(H-st.hmass())),pi,tau

class Perfect:
    R=287.
    k=1.4
    cp=k*R/(k-1)
    def update(self,mode,p,T):
        self.p,self.T=p,T
    def hmass(self): return self.cp*self.T
    def smass(self): return self.cp*np.log(self.T)-self.R*np.log(self.p)
    def rhomass(self): return self.p/(self.R*self.T)
    def speed_sound(self): return np.sqrt(self.k*self.R*self.T)

def exact():
    st=Perfect()
    k,R=st.k,st.R
    for r in [1.5,3.]:
        T,p=500.,5.e5
        z=max(1/r,(2/(k+1))**(k/(k-1)))
        ref=p*np.sqrt(2*k/(R*T*(k-1))*(z**(2/k)-z**((k+1)/k)))
        G=nozzle(st,T,p,p/r)[0]
        print('nozzle r G exact rel',r,G,ref,G/ref-1)
        assert abs(G/ref-1)<.005

def oxygen(X):
    st=heos(('Oxygen','Water','CarbonDioxide'))
    st.set_mole_fractions(np.array(X)/sum(X))
    return st

@lru_cache(1024)
def flux(T,p,X):
    return nozzle(oxygen(X),T,p*BAR,253*BAR)

def area(d):
    return d['mO']/flux(d['T'],d['Po'],tuple(d['Xo']))[0]

def corrected(d):
    return d['mO']*np.sqrt(d['T'])/(d['Po']*BAR)

def partial(d):
    return d['Eo'][1]-CP.PropsSI("T","P",253*BAR*d['Xo'][1],"Q",1,"Water")

def fog(d,T=None):
    """Positive log fugacity ratio means supersaturation."""
    T=d['Eo'][1] if T is None else T
    st=oxygen(d['Xo'])
    w=liquid('Water')
    w.specify_phase(CP.iphase_liquid)
    for gasstate in (st,w): gasstate.update(CP.PT_INPUTS,253*BAR,T)
    return np.log(st.fugacity(1)/w.fugacity(0))

def core(d):
    return expansion(oxygen(d['Xo']),d['T'],d['Po']*BAR,253*BAR,d['eo'])[1]

def rd():
    s=heos(('Oxygen',))
    p=509.e5
    real=expansion(s,772.,p,p/1.94,.79)[0]*1672/1.e6
    gas.TPX=772,p,'O2:1'
    h=gas.h
    gas.SP=gas.s,p/1.94
    ideal=.79*1672*(h-gas.h)/1.e6
    print('RD MW HEOS O2, CT O2, rel vs 189.3',real,ideal,real/189.3-1,ideal/189.3-1)

def matched(kind,z,outside=False,**params):
    def fun(x):
        R,d=evaluate(x,**params)
        return np.r_[R,kind(d)]
    d=evaluate(newton(fun,z),**params)[1]
    check(d)
    assert max(d['Pk'],d['Ppump'])<=593+1.e-6 or outside
    return d

def residual(x,kind,**params):
    R,d=evaluate(x,**params)
    return np.r_[R,kind(d)]

def prices(d,kind):
    x=d['x']
    J=jac(lambda z:residual(z,kind),x)
    print('cond J',np.linalg.cond(J))
    for key,base,sign in [('eo',.78,-1),('ep',.78,-1),('leak',.015,1)]:
        def arg(h): return {key:base+sign*h}
        def solveT(h): return matched(kind,x,**arg(h))['T']
        h=1.e-5
        rhs=(residual(x,kind,**arg(-h))-residual(x,kind,**arg(h)))/(2*h)
        ift=solve(J,rhs)[1]*500*.01
        h=.0005
        fd=(solveT(h)-solveT(-h))/(2*h)*.01
        err=abs(ift/fd-1)
        print(key,'IFT FD relative-error finite-1pt',ift,fd,err,solveT(.01)-d['T'])
        assert err<.01

def check(d):
    mass=d['mO']+d['mF']-O-F
    error=np.abs(d['R']*np.array([1e8,1e8,2e7,2e7])/
        np.array([d['mO']*d['hO'],d['mF']*d['hF'],d['C'],d['D']]))
    assert abs(mass)/485<.0001 and max(error[:2])<.0001
    assert max(error[2:])<.001 and 0<d['xf']<F and 0<d['xo']<O
    return tuple(map(float,(abs(mass),max(error[:2]),max(error[2:]))))

def trace(x):
    def f(z): return evaluate(z)[0]
    g=arc(f,x,[1,0,0,0,0],.085)
    print('r T Pfbar Pmbar O_MW F_MW tangent_T normRinf above_cap')
    passed=0
    for _ in range(35):
        z,t=next(g)
        R,d=evaluate(z)
        check(d)
        print(*(round(q,9) for q in (z[0],d['T'],d['Pf'],d['Pm'],d['A']/1e6,d['B']/1e6,t[1])),
              norm(R,np.inf),d['Pk']>593)
        if t[1]>0:
            if passed==0:
                seed=z
            passed+=1
        if passed>=3: break
    assert passed>=3 and seed[0]>593/(253*1.12)
    def slope(z):
        J=jac(f,z)
        return solve(J[:,1:],-J[:,0])[0]
    fold=newton(lambda z:np.r_[f(z),slope(z)],seed,tol=2e-7)
    print('fold x, Tin, dT/dr, residual',fold,500*fold[1],500*slope(fold),f(fold))
    for r in [fold[0]-.02,fold[0]+.02]:
        pt=matched(lambda d:d['r']-r,fold,outside=True)
        print('side r,T',r,pt['T'])
        assert pt['T']>500*fold[1]

def line(name,d):
    print(name,*(round(q,9) for q in (
        d['r'],d['T'],d['Eo'][1],core(d),d['Pf'],d['Pm'],d['Pk'],d['Ppump'],
        d['xf'],d['xo'],d['Xo'][1],d['A']/1.e6,d['B']/1.e6,d['wk'],area(d),corrected(d))),
        'mass kg/s,energy rel,shaft rel',check(d))

def run():
    import sys
    print('Python CT CP scipy numpy',sys.version.split()[0],ct.__version__,CoolProp.__version__,scipy.__version__,np.__version__)
    np.set_printoptions(precision=11)
    exact()
    rd()
    par=parent()
    print('parent unbalanced')
    for k,v in par.items():print(k,v)
    print('Aeff actual, corr, G pi* tau*',area(par),corrected(par),flux(800.,421.,tuple(par['Xo'])))
    print('parent MW surplus O F',(par['A']-par['C'])/1e6,(par['B']-par['D'])/1e6)
    ref=ratio()[1]
    print('layout r 1.75, O F',O,F)
    for k,v in ref.items():print(k,v)
    x=ref['x']
    fixed=lambda d:d['r']-1.75
    print('case r T Tout Tcore Pf Pm Pk Ppump xf xo Xwater A_MW B_MW wk area corrected')
    for option in [{},{'boost':8},{'boost':40},{'res':0.},{'boost':8,'res':0.},{'jacket':0.},{'jacket':8.e5}]:
        line(str(option),matched(fixed,x,**option))
    line('low r kick test',matched(lambda d:d['r']-1.31,x))
    ap,cp,ar=area(par),corrected(par),area(ref)
    for name,kind in [('ratio',fixed),
                      ('parent nozzle',lambda d:area(d)/ap-1),
                      ('parent corrected',lambda d:corrected(d)/cp-1),
                      ('layout nozzle',lambda d:area(d)/ar-1),
                      ('partial',lambda d:partial(d)/100),
                      ('mixed fug',fog),('core fug',lambda d:fog(d,core(d))),
                      ('cap',lambda d:d['Pm']/593-1)]:
        d=matched(kind,x)
        assert max(d['Pk'],d['Ppump'])<=593+1.e-6
        line(name,d)
        print('constraint, partial K, log fug',kind(d),partial(d),fog(d))
        prices(d,kind)
        if name in ('mixed fug','core fug','partial'):
            print('hold this crossing ratio, allow saturation to move')
            prices(d,lambda state:state['r']-d['r'])
    print('continuation, forced gas beyond cap only to locate fold')
    trace(x)
    print('CPU s and elapsed s including imports',process_time()-start,perf_counter()-wall)

if __name__=='__main__':
    run()
