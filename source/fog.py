"""One-way HEOS path, iterated wet loss. Store histories for the display."""
from moments import *
def solve():
    rows=[];dry=point(cap)
    for frac in (.0,.1,.5,1.):
        for k in (.25,1.):
            @lru_cache(None)
            def price(de):
                d=point(cap,.78-de)
                mean=trial(d,0.,1280,npath=32)[0]['peak']
                patch=trial(d,.05,1280,npath=32)[0]['peak']
                return de-k*(patch*frac+mean*(1-frac))
            de=brentq(price,0,.018,xtol=1e-8)
            d=point(cap,.78-de)
            result,trace=trial(d,.05,1280,record=True,npath=32)
            z=dict(fraction=frac,k=k,debit=de,T_K=d['T'],cost=d['T']-dry['T'],resid=price(de),**result)
            rows.append(z);print(z,flush=True)
            if frac==.1 and k==1.:write('example.csv',trace)
    write('kinetic_cost.csv',rows)
if __name__=='__main__':solve()
