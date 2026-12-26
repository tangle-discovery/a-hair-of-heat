"""Reduced Hill moment transport with Young growth. Threshold = 1 ppm by mass."""
from boundaries import *
from math import tanh
kb=1.380649e-23
m=.01801528/6.02214076e23
R=kb/m
def tension(T): 
    z=1-T/647.096
    return .2358*z**1.256*(1-.625*z)
def birth(T,ls,number,rhol,sig):
    if ls<=1.e-9:return 0.,0.
    v=m/rhol
    rc=2*sig*v/(kb*T*ls)
    j=sqrt(2*sig/(pi*m))*v*number**2*exp(-4*pi*rc**2*sig/(3*kb*T))
    return j,rc
def grow(T,ls,r,rc,p,rhol,latent,steam):
    if ls<=0 or r<=rc:return 0.
    # Young heat-transfer resistance, beta=1 and q_c=1.
    # Transport values guessed for the carrier or pure steam.
    g,mu,k,Pr,Rg=(1.3,2.e-5,.051,1.,R) if steam else (1.36,2.8e-5,.042,.74,263.)
    dT=R*T*T/latent*ls
    kn=mu*sqrt(pi*Rg*T/2)/p/(2*r)
    a=R*(T+dT)/latent
    xi=a*(3.25*(1-tanh(p/1e4-2))-.5-.5*(g+1)/(2*(g-1))*a)
    return k*dT*(1-rc/r)/(rhol*latent*r*(1/(1+2*kn)+3.78*(1-xi)*kn/Pr))
def advance(M,dr):
    # Translation of a size distribution when the same growth speed is assigned
    # to all radii during one short step.
    N,A,B,C=M
    return (N,A+dr*N,B+2*dr*A+dr*dr*N,C+3*dr*B+3*dr*dr*A+dr**3*N)
def moments(samples,Y,steam=False,scale=1.,record=False):
    M=(0.,)*4
    onset=None
    rhol=780. if steam else 910.
    Lh=1.58e6 if steam else 2.1e6
    conv=4*pi/3*rhol
    w=0.;peak=0.;trace=[];Jmax=0
    prev=samples[0][0]
    for t,p,T,rho,cp0,ls0 in samples:
        dt=t-prev;prev=t
        # Local feedback from latent heating and loss of vapour. First-order in wetness.
        def sup(w):
            return ls0-Lh**2*w/(R*T*T*cp0)+(0 if steam else log(max(1-w/Y,1e-16)))
        ls=sup(w)
        Tw=T+Lh*w/cp0
        j,rc=birth(Tw,ls,(Y-w)*rho/m,rhol,tension(Tw)*scale)
        Jmax=max(j,Jmax)
        if ls>0 and j*dt/rho>1e-60:
            dn=j*dt/rho
            M=tuple(z+dn*rc**k for k,z in enumerate(M))
        if M[0]>0 and ls>0:
            r=M[1]/M[0]
            dr=max(0,grow(Tw,ls,r,rc,p,rhol,Lh,steam)*dt)
            Z=advance(M,dr)
            w1=conv*Z[3]
            if sup(w1)<0:
                # positivity / energy limiter
                w1=brentq(sup,w,min(w1,Y))
                a=(w1/(conv*Z[3]))**(1/3)
                Z=tuple(z*a**k for k,z in enumerate(Z))
            M,w=Z,w1
        if w>=1.e-6 and onset is None:onset=p
        peak=max(w,peak)
        if record:trace.append(dict(t_s=t,p_Pa=p,Tdry_K=T,T_K=Tw,logS=ls,J_m3s=j,M0_kg=M[0],M1_m_kg=M[1],M2_m2_kg=M[2],M3_m3_kg=M[3],wet=w))
    return dict(peak=peak,first_Pa=onset,Jmax=Jmax,number=M[0]),trace
def cold():
    T=229.76
    j,r=birth(T,log(44.3),600.7/(kb*T),980.,tension(T))
    print('Kim H2O',j,'vs 6.6e22, ratio',j/6.6e22,'critical radius',r)
def steamtest():
    # Dry HEOS isentropic path until first onset. Nozzle pressure history not on file.
    s=cp.AbstractState('HEOS','Water');s.specify_phase(cp.iphase_gas)
    T=615.2;s.update(cp.PT_INPUTS,100.7e5,T);s0=s.smass()
    a=[]
    for p in np.linspace(100.7e5,30e5,1200):
        try:
            for _ in range(10):
                s.update(cp.PT_INPUTS,p,T)
                d=(s.smass()-s0)*T/s.cpmass()
                if abs(d)<1.e-7:break
                T-=d
            else:break
            liq.update(cp.PT_INPUTS,p,T) if T<sat_temp(p) else None
            ls=log(s.fugacity(0)/liq.fugacity(0)) if T<sat_temp(p) else log(p/satp(T))
            a.append((log(100.7e5/p),p,T,s.rhomass(),s.cpmass(),ls))
        except ValueError:break
    for rate in [2000,8000,32000]:
        samples=np.array(a);samples[:,0]/=rate
        result,trace=moments(samples,1.,True,record=True)
        print('steam',rate,len(trace),a[-1][1],result,flush=True)
        if rate==8000:write('steam.csv',trace)
def sat_temp(p):
    sat.update(cp.PQ_INPUTS,p,1)
    return sat.T()
def trial(d,cold=.05,n=640,scale=1.,record=False,npath=16):
    X=Xnorm(d)
    a=path(d,cold,npath)
    # Interpolate the resolved dry path in time on a denser grid.
    ls=np.array([logS('HEOS',p,T,X) for p,T in a[:,2:4]])
    dense=PchipInterpolator(a[:,1],np.column_stack((a[:,1:4],a[:,5:7],ls)))(np.linspace(0,a[-1,1],n+1))
    result,trace=moments(dense,massfrac(X),False,scale,record)
    return result,trace
def cases():
    cold();steamtest()
    d=point(cap)
    rows=[]
    for c in [0.,.05]:
        for n,steps in [(320,8),(640,16),(1280,32),(2560,64)]:
            result,trace=trial(d,c,n,1.,True,steps)
            print('grid',c,n,result,flush=True)
            if n==2560:write('streak.csv' if c else 'mean.csv',trace)
            rows.append(dict(cold=c,time_steps=n,stations=steps+1,**result))
    write('kinetic_grid.csv',rows)
if __name__=='__main__':cases()
