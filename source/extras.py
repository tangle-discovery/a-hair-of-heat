"""Independent, paired full solves of the accessory penalties."""
from response import digest
import reference as m
import itertools,csv
from pathlib import Path
root=Path(__file__).parent
def run():
    Ap=m.area(m.parent())
    start=m.ratio()[1]['x']
    with (root/'penalties.csv').open('w') as f:
        out=csv.writer(f)
        out.writerow(['constraint','eo','change','dose','boost_eta','before_K','after_K','delta_K','max_scaled_residual','geometry_sha256'])
        for k,fun in [('redrawn',lambda d:d['r']-1.75),('parent',lambda d:m.area(d)/Ap-1)]:
            for eta in [.765,.78,.795]:
                def solve(**kw):
                    return m.matched(fun,start,eo=kw.pop('eo',eta),**kw)
                base=solve()
                none=solve(boost=8)
                def emit(label,dose,b,a):
                    out.writerow([k,eta,label,dose,a['boost_eta'],b['T'],a['T'],a['T']-b['T'],max(abs(m.residual(a['x'],fun,eo=a['eo'],leak=a['leak'],boost=a['boost'],boost_eta=a['boost_eta']))),digest()])
                for boost,eb in itertools.product((20,40),(.35,.45,.55)):
                    emit('boost_bar',boost,none,solve(boost=boost,boost_eta=eb))
                for key,span in [('roughness_um',(0,.015,.03)),('edge_0.1mm',(.0006,.0028,.005))]:
                    for debit in span:
                        emit(key,debit,base,solve(eo=eta-debit))
                emit('housing_bypass',.01,base,solve(leak=.025))
                print(k,eta,flush=True)
if __name__=='__main__':run()
