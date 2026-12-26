"""Keeper transcriptions. No turbine performance or leakage predictor is used."""
from pathlib import Path
import csv,json,math,hashlib
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'forecast.json').read_bytes()).hexdigest()=='0f7a2781b4985f5bd3e3bf754bf82ea616a6470dfa5e153a7db372541580aa55'
rows=[]
def put(group,case,name,val,sigma,ref):
    rows.append(dict(group=group,case=case,name=name,observed=val,uncertainty=sigma,source=ref))
# Flow in kg/s, signed angle in degrees from axial.
# The final pair is either a map contour reading (left, speed, right, lo, hi),
# or a reading from Fig 12 (pixel y). All annotations in opening.md.
nasa={
 (.5,1.4):None, (.7,1.4):None,
 (.5,1.7):(2.262,-33.5,(355,407,414,75,80)),
 (.5,2.):(2.300,-41.,(382,411,446,75,80)),
 (.7,1.7):(2.247,-6.,(513,538,585,85,87.5)),
 (.7,2.):(2.293,-23.,(531,550,584,85,87.5)),
 (1.,1.4):(2.093,42.,None),(1.,1.7):(2.233,25.5,225),(1.,2.):(2.275,9.,167)
}
for case,data in sorted(nasa.items()):
    group='NASA-19740018139'
    if data is None:
        for name in ('flow','angle','efficiency'):
            put(group,case,name,None,None,'TN D-7625 Figs 8 to 11. Ratio below measured speed line')
        continue
    m,a,chart=data
    put(group,case,'flow',m,.008,'TN D-7625 p.16 Fig.8 curve')
    put(group,case,'angle',a,1.5,'TN D-7625 p.16 Fig.10 mid-height curve')
    if chart is None:
        put(group,case,'efficiency',None,None,'TN D-7625 pp.17,19 Figs 11a,12. Ratio below efficiency chart. Torque reduction separately in opening.md')
    elif isinstance(chart,tuple):
        x1,x,x2,e1,e2=chart
        put(group,case,'efficiency',round(e1+(e2-e1)*(x-x1)/(x2-x1),1),1.5,'TN D-7625 p.17 Fig.11a contour interpolation')
    else:
        put(group,case,'efficiency',round(90+(208-chart)*4/144,1),.5,'TN D-7625 p.19 Fig.12 solid curve')
# Unscored cross-check. Standard air with guessed R and gamma.
g,R=1.4,287.
print('Supplementary 100% 1.4 torque efficiency, percent',100*23.1*1892.8/2.093/(R*g/(g-1)*288.2*(1-1.4**((1-g)/g))))
def first(b,c,e1,e2):
    return c*math.sqrt(2*g/((g-1)*R)*(b**(-e1)-b**(-e2)))
def reduced(marker):
    x,y,u,v=marker
    # PDF points in Figs. 4,10. Exact axis endpoints rounded to 0.001 pt.
    beta=1+2*(x-123.448)/(309.597-123.448)
    m=.3*(388.451-y)/(388.451-249.919)
    b=1+.2*(u-120.643)/(307.921-120.643)
    c=.7*(731.384-v)/(731.384-592.049)
    return (beta,m,b,c,first(b,c,1/g,g+1/g),first(b,c,1/g,(g+1)/g),first(b,c,2/g,(g+1)/g))
with (D/'seal-reduction.csv').open('w',newline='') as out:
    writer=csv.writer(out)
    writer.writerow(['mm','ratio','lo_ratio','hi_ratio','kg_s','first_ratio','Cd','literal','grouped','St_Venant'])
    for gap,marks in json.loads((D/'markers.json').read_text()).items():
        source=sorted(map(reduced,marks))
        for ratio in (1.3,2.):
            low=max(t for t in source if t[0]<ratio)
            high=min(t for t in source if t[0]>ratio)
            a=(ratio-low[0])/(high[0]-low[0])
            values=[l+a*(h-l) for l,h in zip(low[1:],high[1:])]
            writer.writerow([gap,ratio,round(low[0],6),round(high[0],6)]+[round(x,7) for x in values])
            put('ETC9-268',[float(gap),ratio],'flow',round(values[3],6),.0005,
              'ETC9 paper 268 Figs 4,10 paired and interpolated. Eq.11 literal. Ambiguous exponents. See seal-reduction.csv')
assert len(rows)==33
(D/'observed.json').write_text(json.dumps(rows,indent=2)+'\n')
# Dimensions from Eqs. 4-6. Two separate hypothetical inlet conditions.
with (D/'seal-reduction.csv').open() as src,(D/'seal-check.csv').open('w', newline='') as dst:
    w=csv.writer(dst)
    w.writerow(['mm','ratio','interpretation','area_m2','T0_K_if_100kPa','P0_kPa_if_293K'])
    for r in csv.DictReader(src):
        area=.4*float(r['mm'])*.001
        for name in ('literal','grouped','St_Venant'):
            mass=float(r['kg_s'])
            f=float(r[name])
            w.writerow([r['mm'],r['ratio'],name,round(area,5),round((100000*area*f/mass)**2,1),round(mass*math.sqrt(293)/(area*f*1000),2)])
