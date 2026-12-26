"""Recompute each dry crossing and compare a change made at the old ratio."""
from boundaries import point,cap,potential,outlet,ref,write,root
import numpy as np
from time import process_time
import csv
def run():
    start=process_time()
    rows=[]
    limits=list(csv.DictReader((root/'rain/minimum.csv').open()))
    fields=list(csv.DictReader((root/'transfer.csv').open()))
    scenarios={'one point':.79,'static slope':.78-.0031*.08/.34}
    for f in fields:
        scenarios[f["solver"]+' '+f["cells"]]=.78-float(f['loss_points'])/100
    for limit in limits:
        tag,cold=limit['tag'],float(limit['streak'])
        if cold!=.05:continue
        base=point(float(limit['ratio']))
        def edge(x,eta):
            residual,d=ref.evaluate(x,eo=eta)
            return np.r_[residual,potential(tag,d,cold)]
        assert abs(base['T']-float(limit['minimum_K']))<.001
        bx=ref.newton(lambda x:edge(x,.78),base['x'])
        _,b=ref.evaluate(bx)
        p,t,rho,c=outlet(b,cold)
        # At first dew, Tw equals the local cold gas temperature for g = 60/(t-tm).
        critical=60/(t-b['tm'])
        slope=-np.linalg.solve(ref.jac(lambda x:edge(x,.78),bx),
            (edge(bx,.78001)-edge(bx,.77999))/.00002)[1]*500
        for label,eta in scenarios.items():
            x=ref.newton(lambda x:edge(x,eta),bx)
            _,d=ref.evaluate(x,eo=eta)
            residual=max(abs(edge(x,eta)))
            assert d['r']<=cap and residual<1e-8
            fixed=point(b['r'],eta)
            if label=='one point':
                def center(eps):
                    return (ref.newton(lambda x:edge(x,.78+eps),bx)[1]-
                            ref.newton(lambda x:edge(x,.78-eps),bx)[1])*500/(2*eps)
                check=center(1e-4)
                assert abs(check/slope-1)<.01
            rows.append(dict(model=tag,change=label,eta=eta,base_ratio=b['r'],base_K=b['T'],
                    fixed_K=fixed['T'],fixed_change_K=fixed['T']-b['T'],
                    dry_ratio=d['r'],dry_K=d['T'],dry_change_K=d['T']-b['T'],
                    retained=(d['T']-b['T'])/(fixed['T']-b['T']),local_K_point=slope*.01,
                    fd_K_point=check*.01,base_exit_K=t,base_coolant_K=b['tm'],wall_crossover=critical,
                    max_scaled_residual=residual))
        print(tag,rows[-len(scenarios)],flush=True)
    write('paired.csv',rows)
    print('CPU seconds',process_time()-start)
if __name__=='__main__':run()
