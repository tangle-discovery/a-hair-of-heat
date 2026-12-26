import CoolProp, CoolProp.CoolProp as cp
bar=1e5
p=253*bar
y=.045
limit=593*bar/(1.12*p)
dew=cp.PropsSI("T","P",y*p,"Q",1,"HEOS::Water")
print(CoolProp.__version__, "partial bar, dew K, r cap, kick floor bar",y*p/bar,dew,limit,1.12*459)

import scipy,sys
from scipy.optimize import brentq
from functools import lru_cache
print(sys.version.split()[0],scipy.__version__)
# Benchmark assumptions. Drive equivalent folds in bypass and reserve. All enthalpies in J/kg.
m, mt, p0, T0, shaft = 379.5,363.,8*bar,90.,.985/1.1
default=(.78,.45,.78,.78,shaft)
lox=cp.AbstractState("HEOS","Oxygen")
@lru_cache(None)
def load(r,opt):
    eta,beta,main,kick,drive=opt
    lox.update(cp.PT_INPUTS,p0,T0)
    def step(P,e):
        h,s=lox.hmass(),lox.smass()
        lox.update(cp.PSmass_INPUTS,P,s)
        dh=(lox.hmass()-h)/e
        lox.update(cp.HmassP_INPUTS,h+dh,P)
        return dh
    a=step(20*bar,beta)
    b=step(1.12*p*r,main)
    c=step(1.12*459*bar,kick) if r<459/253 else 0.
    return m*(a+b+.04*c)/(drive*mt),a,b,c

def root(f,a,b):
    return brentq(f,a,b,xtol=2e-10)

def case(names,frac,mode):
    print(names,frac,mode)
    gas=cp.AbstractState("HEOS",names)
    if len(frac)>1:
        gas.set_mole_fractions(frac)
        gas.specify_phase(cp.iphase_gas)
    def hs(r,T):
        gas.update(cp.PT_INPUTS,r*p,T)
        return gas.hmass(),gas.smass()
    def fug(T):
        hs(1,T)
        water.update(cp.PT_INPUTS,p,T)
        return gas.fugacity(1)-water.fugacity(0)
    D=dew
    if mode=='fug':
        water=cp.AbstractState("HEOS","Water")
        D=root(fug,405.,490.)
        print('fugacity Pa, residual Pa',gas.fugacity(1),fug(D))
    hd=hs(1,D)[0]
    def power(r,T,opt):
        h,s=hs(r,T)
        ts=root(lambda t: hs(1,t)[1]-s,0.65*T,1.03*T)
        return opt[0]*(h-hs(1,ts)[0])
    def solve(opt,rfix=None):
        # At the corner h_in = h_dew + pump demand per turbine kg.
        def req(r):
            w=load(r,opt)[0]
            return root(lambda t: hs(r,t)[0]-hd-w,D-50,D+220)
        def gap(r):
            return power(r,req(r),opt)-load(r,opt)[0]
        r=root(gap,1.1,2.45) if rfix is None else rfix
        w,a,b,c=load(r,opt)
        Tp=root(lambda t: power(r,t,opt)-w,360,850)
        Td=root(lambda t: hs(r,t)[0]-hd-power(r,t,opt),D-50,D+220)
        T=max(Tp,Td)
        h=hs(r,T)[0]
        W=power(r,T,opt)
        out=root(lambda t:hs(1,t)[0]-h+W,330,850)
        if rfix is None:
            assert abs(Tp-Td)<1e-5
        return r,T,out,Tp,Td,(W-w)*mt/1e6,1.12*r*253,max(1.12*r*253,1.12*459),w*mt/1e6
    def scan(v,opt):
        # At the claimed minimum, check the power side to its left and dew to its right.
        r0,t=v[:2]
        def gap(r):
            h=hs(r,t)[0]
            w=power(r,t,opt)
            return w-load(r,opt)[0],h-w-hd
        left=[gap(1+(r0-1)*i/100)[0] for i in range(101)]
        right=[gap(r0+(limit-r0)*i/100)[1] for i in range(101)]
        assert max(left[:-1])<0 and max(right[1:])<0
        assert max(abs(left[-1]),abs(right[0]))<1e-4
        print("closest misses signed J/kg left right, root residuals",max(left[:-1]),max(right[1:]),left[-1],right[0])
    base=solve(default)
    print('D K, pump w J/kg turbine, booster main kick J/kg stage',D,load(base[0],default))
    print('r Tin Tout Tpower Tdry excessMW mainbar kickbar requiredMW deltaK')
    def report(what,v):
        print(what,*(round(x,8) for x in (*v,v[1]-base[1])))
    report('base',base)
    scan(base,default)
    for i,d,name in [(0,-.01,'t-'),(0,.01,'t+'),(2,-.01,'main-'),(2,.01,'main+')]:
        opt=list(default)
        opt[i]+=d
        opt=tuple(opt)
        v=solve(opt)
        report(name,v)
        if name=='t-': scan(v,opt)
        report(name+'fixed',solve(opt,base[0]))
        if v[0]>limit:
            report(name+'cap',solve(opt,limit))
    report('atCap',solve(default,limit))
    wc=load(limit,default)[0]
    tc=root(lambda t:hs(limit,t)[0]-hd-wc,D-50,D+220)
    print("eta for both equalities at cap, inlet K",wc*default[0]/power(limit,tc,default),tc)
    for r in [base[0]-.01,base[0]+.01]:
        report('nearby',solve(default,r))

case("Oxygen",[1.],"pure")
case("Oxygen&Water&CarbonDioxide",[.9325,.045,.0225],"pure")
case("Oxygen&Water&CarbonDioxide",[.9325,.045,.0225],"fug")
