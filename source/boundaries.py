"""Equilibrium and surface screens. Property transfer uncertainty is structural."""
from rainpath import *
from scipy.interpolate import PchipInterpolator
def Xnorm(d):return d['Xo']/sum(d['Xo'])
def outlet(d,cold):
    T=d['T']*(1-cold)
    gas=ref.oxygen(Xnorm(d))
    te=ref.expansion(gas,T,d['Po']*1e5,P,d['eo'])[1]
    p,t,cx,rho,c=state(gas,P,te,d['mO']*(1-d['leak'])/A,0.)
    return p,t,rho,c
def massfrac(x):
    return x[1]*.018015/np.dot(x,[.031999,.018015,.04401])
def potential(tag,d,cold,g=None):
    p,t,_,c=outlet(d,cold)
    if g is not None:t=(t+60+g*d['tm'])/(1+g)
    if t>580:return -2.
    if t<365:return 2.
    return logS(tag,p,t,Xnorm(d))
def boundaries():
    curve=[]
    for r in [1.5,1.6,1.7,1.75,1.8,1.85,1.9,1.95,2,2.05,cap,2.15]:
        d=point(r)
        print('ratio',r,d['T'],flush=True)
        z=dict(ratio=r)
        @lru_cache(None)
        def at(T):return inc(d,T)
        for tag in ['ideal','PR','HEOS']:
            for cold in [0,.05]:
                f=lambda T:potential(tag,at(T),cold)
                z[tag+('_cold' if cold else '')]=brentq(f,410.,605.,xtol=1.e-3)
        for g in [0,.15,.25,.4]:
            f=lambda T:potential('HEOS',at(T),.05,g)
            z['wall_'+str(g)]=brentq(f,375,740,xtol=1.e-3)
        print(z,flush=True)
        curve.append(z)
    write('lines.csv',curve)
def freeze(P):
    # IAPWS ice Ih melting curve
    def p(t):
        return 611.657*(1+sum(a*(1-(t/273.16)**b) for a,b in [(1.19539337e6,3),(8.08183159e4,25.75),(3.33826860e3,103.75)]))
    return brentq(lambda t:p(t)-P,252.,273.16)
def film(d,g,cold):
    p,t,rho,c=outlet(d,cold); hot=t+60
    x=Xnorm(d)
    Y=massfrac(x)
    Td=brentq(lambda T:logS('HEOS',p,T,x),390,520)
    Tm=freeze(p)
    dry=(hot+g*d['tm'])/(1+g)
    # Approximate Lewis number 1, h_g = 5000 W/m²/K. Saturation at surface.
    def sink(T):
        if T>=Td:return 0.
        if T<300:return Y
        def f(y):
            a=x.copy();a[1]=y;a[0]=1-y-x[2]
            return logS('ideal' if T<370 else 'HEOS',p,T,a)
        try:y=brentq(f,1e-10,x[1])
        except ValueError:y=min(x[1],satp(T)/p)
        a=x.copy();a[1]=y;a[0]=1-y-x[2]
        return max(0,Y-massfrac(a))
    def heat(T,ice=False):
        return hot-T+g*(d['tm']-T)+sink(T)*(2.35e6+333500*ice)/c
    if dry>=Td:tw,phase=dry,'dry'
    elif heat(Tm)>0:tw,phase=brentq(heat,Tm,Td),'water'
    elif heat(Tm,True)<0:tw,phase=brentq(lambda T:heat(T,True),dry,Tm),'ice'
    else:tw,phase=Tm,'freezing'
    return dict(ratio=d['r'],streak=cold,conductance_ratio=g,coolant_K=d['tm'],hot_K=hot,dew_K=Td,melt_K=Tm,dry_wall_K=dry,wall_K=tw,phase=phase,initial_kg_m2_s=5000*sink(tw)/c)
def wetmass(d,tag,cold=0.,latent=1.):
    X=Xnorm(d)
    p,t,_,c=outlet(d,cold)
    if logS(tag,p,t,X)<=0:return 0.
    def f(w):
        m=np.dot(X,[.031999,.018015,.04401])
        x=X.copy();x[1]-=w*m/.018015
        return logS(tag,p,t+latent*w*2.1e6/c,x/sum(x))
    return brentq(f,0,massfrac(X)*.9999)
def limits():
    limits=[]
    for cold in [0.,.05]:
        for tag in ['ideal','HEOS','PR']:
            f=lambda r:potential(tag,point(r),cold)
            r=cap if f(cap)<=0 else brentq(f,1.55,cap,xtol=1e-6)
            d=point(r)
            limits.append(dict(tag=tag,streak=cold,ratio=r,minimum_K=d['T'],binding='cap' if r==cap else 'dew'))
    write('minimum.csv',limits)
    print(limits,flush=True)
    d=point(cap)
    write('surface.csv',[film(d,g,cold) for cold in [0,.05] for g in [0,.10,.15,.2,.25,.4,.6,1,1.5,2,2.5,3,4,5]])
    rows=[]
    for tag in ['ideal','PR','HEOS']:
        for cold in [0.,.05]:
            for penalty in [.25,1.]:
                def eq(de):
                    st=point(cap,.78-de)
                    return de-penalty*wetmass(st,tag,cold)
                de=brentq(eq,0,.025,xtol=1e-8)
                st=point(cap,.78-de)
                rows.append(dict(tag=tag,cold=cold,factor=penalty,ratio=cap,liquid=de/penalty,toll_K=st['T']-d['T'],Tin_K=st['T']))
    write('wet.csv',rows)
    print(rows,flush=True)
if __name__=='__main__':
    limits()
    boundaries()
