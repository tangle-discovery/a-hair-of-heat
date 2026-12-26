"""Blind forecasts. See protocol.md before interpreting the controls."""
from math import *
from dew import water
import json
def seal(g,r,n=4):
    c=g/2.79
    mu=1/sqrt(1-(n-1)/n*c/(c+.02))
    return .65*mu*sqrt((1-r**-2)/(n+log(r))/287.05)
def rig(n,r,twist=False):
    # Corrected nozzle flow modified by rotating-frame kinetic energy.
    cp=1005.; T=288.15; R=287.05
    d=1-r**(-R/cp); d0=1-1.818**(-R/cp)
    u=152.4*n
    # Fit only the disclosed design flow. Approximate the row speed sensitivity from
    # relative head U²/(2cpT). Limit the ellipse at the last-row sonic condition.
    def cap(r,n):
        return sqrt(1-min(2.24,r)**-2+.081*(n*n-1))
    m=1.207*cap(r,n)/cap(1.818,1)
    # Off-design incidence loss and parabolic work coefficient.
    x=n*sqrt(d0/d)
    eta=(.880 if twist else .871)*max(0,x*(2-x))
    # Fixed relative exit angle at midspan.
    # Solve continuity for exit axial speed with a compressible static correction.
    t03=T*(1-eta*d)
    def exit(m,r,u,t03):
        from scipy.optimize import brentq, minimize_scalar
        def q(v):
            swirl=u-v*tan(radians(58.3))
            z=1-(v*v+swirl*swirl)/(2*cp*t03)
            return v*(101300*pi*.23495*.01905)/(R*t03*r)*max(0,z)**(cp/R-1)
        peak=minimize_scalar(lambda v:-q(v),bounds=(0,340),method='bounded').x
        return peak if q(peak)<m else brentq(lambda v:q(v)-m,0,peak)
    vx=exit(m,r,u,t03)
    a=degrees(atan(u/vx-tan(radians(58.3))))
    return 100*eta,m,a
def forecast():
    rows=[]
    def put(group,case,name,unit,val,band,allow,metric):
        rows.append(dict(group=group,case=case,name=name,units=unit,forecast=val,low=band[0],high=band[1],allowance=allow,metric=metric))
    for g in [.13,.25,.51]:
        for r in [1.3,2.]:
            q=seal(g,r)
            put('seal',[g,r],'flow','s sqrt(K)/m',q,[q*.8,q*1.2],.1,'relative')
    for T in [523,573]:
        pred=[water(T,25e6,m) for m in ['ideal','HEOS','PR','SRK']]
        put('water',[T,25],'y','mol/mol',pred[1],[min(pred),max(pred)],.2,'relative')
    for twist in [False,True]:
        for n in [.4,.7,1.1]:
            for r in [1.4,2.2,2.8]:
                e,m,a=rig(n,r,twist)
                mode='twisted' if twist else 'untwisted'
                put(mode,[n,r],'efficiency','percent',e,[max(0,e-9),min(100,e+9)],3,'absolute')
                put(mode,[n,r],'flow','kg/s',m,[.92*m,1.08*m],.03,'relative')
                put(mode,[n,r],'angle','degree',a,[a-12,a+12],4,'absolute')
    return rows
if __name__=='__main__':
    print(json.dumps(forecast(),indent=2,allow_nan=False))
