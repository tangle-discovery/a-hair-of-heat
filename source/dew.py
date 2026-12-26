"""Vapour root in equilibrium with pure liquid. Units Pa, K, mol/mol."""
import CoolProp.CoolProp as C
from scipy.optimize import brentq
import numpy as np
def water(T,P,model='HEOS',co2=0):
    w=C.AbstractState('HEOS','Water')
    w.update(C.QT_INPUTS,0,T)
    ps=w.p()
    if model=='ideal':return ps/P
    w.update(C.PT_INPUTS,P,T)
    fl=w.fugacity(0)
    g=C.AbstractState(model,'Oxygen&Water'+('&CarbonDioxide' if co2 else ''))
    g.specify_phase(C.iphase_gas)
    def f(x):
        g.set_mole_fractions([1-x-co2,x]+([co2] if co2 else []))
        g.update(C.PT_INPUTS,P,T)
        return g.fugacity(1)/fl-1
    low=1e-7
    for high in np.linspace(ps/P/2,0.96-co2,45):
        if f(high)>=0:return brentq(f,low,high)
        low=high
    raise ValueError('No vapour crossing')
if __name__=='__main__':
    for T in [450,523,573]:
        for m in ['ideal','PR','HEOS','SRK']:
            try:print(T,m,water(T,25e6,m))
            except Exception as e:print(e)
