"""Resolve the last printed power change into flow and work. No CFD run required."""
from pathlib import Path
import csv,hashlib,sys,io,math
source=Path(__file__).resolve().parents[1]
def pair(a,b):
    # kJ/kg, kg/s, kW. Enthalpies use the solver's common datum.
    va,vb=[r['kW']/r['m1'] for r in [a,b]]
    power=b['kW']-a['kW']
    by_mass=(b['m1']-a['m1'])*(va+vb)/2
    by_work=(vb-va)*(a['m1']+b['m1'])/2
    assert abs(power-by_mass-by_work)<1e-7
    def defect(r,zero):
        return r['m1']*(r['h1']-zero)-r['m2']*(r['h2']-zero)-r['kW']
    def change(z):return defect(b,z)-defect(a,z)
    mass=max(abs(1-r['m2']/r['m1']) for r in [a,b])
    energy=max(abs(defect(r,0)/(r['m1']*r['h1'])) for r in [a,b])
    m0=363
    return dict(base=a['case'],wide=b['case'],power_kW=power,flow_term_kW=by_mass,
        specific_work_term_kW=by_work,common_363_kW=(vb-va)*m0,
        defect_change_kW=change(0),defect_change_zero_at_mean_exit_kW=change((a['h2']+b['h2'])/2),
        worst_mass_pct=100*mass,worst_flux_pct=100*energy,
        both_below_0p01pct=mass<.0001 and energy<.0001)
if __name__=='__main__':
    if len(sys.argv)>1:
        raw=Path(sys.argv[1]).read_text()
    else:
        text=(source/'stage/progress.md').read_text()
        raw=text[text.index('case,rc,cpu,wall,step,pt1'):].split('\n\n')[0]
    data=list(csv.DictReader(io.StringIO(raw)))
    assert len(data)>0 and len(data)%2==0
    for row in data:
        for key in ('step','kW','m1','m2','h1','h2'):
            row[key]=float(row[key])
            if not math.isfinite(row[key]):raise ValueError(key)
    for i in range(0,len(data),2):
        x,y=data[i:i+2]
        if x['step']!=y['step']:raise ValueError('Unmatched reporting step')
        res=pair(x,y)
        res['table_sha256']=hashlib.sha256(raw.encode()).hexdigest()
        if i==0:
            w=csv.DictWriter(sys.stdout,res.keys(),lineterminator='\n')
            w.writeheader()
        w.writerow(res)
