"""Build SVG and embed a measured-in-time history sampled from the fog calculation."""
from pathlib import Path
import csv,json,math
root=Path(__file__).parent
def tab(name):
    rows=list(csv.DictReader((root/'rain'/(name+'.csv')).open()))
    assert all(r["geometry_sha256"]==geometry for r in rows)
    return rows
geometry=json.loads((root/'response.json').read_text())['geometry']
x=lambda r:70+510*(float(r)-1.60)/.493
y=lambda t:359-1.87*(float(t)-440)
els=['<svg xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto" viewBox="0 0 794 512" role="img" aria-label="At first dew the needed heat and the heat to avoid fog cross near 536 K. Waiting for droplets moves this to 515 K. Cooling exposed metal can raise it to 562 K."><rect width="100%" height="100%" fill="#081521"/><g fill="#d8e7ee" font-family="system-ui,sans-serif" font-size="16">']
def text(i,j,t,size=16,c='#c9dde9',anchor='start'):
    els.append(f'<text x="{i}" y="{j}" text-anchor="{anchor}" fill="{c}" font-size="{size}">{t}</text>')
text(26,36,'What sets the coldest fire?',26,'white')
text(26,62,'Calculated · 5% cold patch · turbine inlet, K')
for t in [440,460,480,500,520,540,560,580,600]:
    els.append(f'<path stroke="#26394a" d="M70 {y(t)}h510"/>')
    text(58,y(t)+5,t,14,anchor='end')
for r in [1.6,1.7,1.8,1.9,2.,2.093]:text(x(r),386,r,15,anchor='middle')
text(320,413,'Total pressure ratio',16,anchor='middle')
def path(rows,key,col,label,delta=4,dash=''):
    a=[(x(q['ratio']),y(q[key])) for q in rows if 1.6<=float(q['ratio'])<=2.09275]
    els.append('<path d="M'+' L'.join('%.2f %.2f'%i for i in a)+f'" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="{dash or "none"}"/>')
    text(595,a[-1][1]+delta,label,16,col)
lines=tab('lines')
path(lines,'wall_0.25','#e3b8ec','Cooled wall')
path(lines,'HEOS_cold','#90def9','Equilibrium')
path(tab('delayed'),'streak','#c9efc4','Droplet delay',dash='6 4')
path(tab('power'),'T_K','#ffc081','Pump demand')
path(lines,'wall_0','#ae9eb0','Warm blade',dash='2 5')
for f,k,t in [('drywall','power_K',561.75),('minimum','minimum_K',536.31),('delayed_min','T_K',514.84)]:
    a=min(tab(f),key=lambda r:abs(float(r[k])-t))
    i,j=x(a['ratio']),y(a[k]);els.append(f'<circle cx="{i}" cy="{j}" r="5.5" fill="white" stroke="#061222" stroke-width="2"/>')
    text(i+6,j-12,'%.0f K'%float(a[k]),16,'white')
text(26,447,'At each ratio the highest applicable line sets the limit.')
text(26,471,'Estimated wall conductance ratios of 0 and 0.25. Real-fluid mixture.')
text(26,495,'Geometry SHA-256  '+geometry,11)
els.append('</g></svg>')
(root/'rain.svg').write_text(''.join(els))
rows=tab('example')
sel=[dict(t=round(float(a['t_s'])*1e6,1),p=round(float(a['p_Pa'])*1e-5,1),T=round(float(a['T_K']),2),w=round(float(a['wet'])*100,7)) for a in rows[::4]]
(root/'rain/trace.json').write_text(json.dumps(sel,separators=(',',':')))
# Companion chart keeps the wider mathematical branch on its own pressure axis.
els=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 794 434" role="img" aria-label="Dry and wet limits, with the power line turning beyond the pump cap."><rect width="794" height="434" fill="#081521"/><g fill="#d8e7ee" font-family="system-ui,sans-serif">']
x=lambda r:66+678*(float(r)-1.6)/1.5
y=lambda t:296-1.72*(float(t)-470)
text(24,34,'The coldest fire lies before the turn',25,'white')
text(24,59,'Inlet, K · equilibrium dry and guessed wet limits in a 5% cold patch',15)
cap=max(float(q['ratio']) for q in tab('power') if q['within_cap']=='1')
els.append(f'<rect x="{x(cap)}" y="74" width="{744-x(cap)}" height="222" fill="#ffffff0b"/>')
for t in [480,500,520,540,560,580,600]:
    els.append(f'<path stroke="#324456" d="M66 {y(t)}h678"/>')
    text(56,y(t)+4,t,13,anchor='end')
for r in [1.6,1.8,2.09,2.4,2.6,2.82,3.1]:text(x(r),317,r,14,anchor='middle')
def points(rows,key):
    return ' '.join('%.2f,%.2f'%(x(r['ratio']),y(r[key])) for r in rows)
rows=[r for r in tab('lines') if 1.60<=float(r['ratio'])<=cap]
els.append('<polygon fill="#68cbff" fill-opacity="0.16" points="'+points(rows,'ideal_cold')+' '+points(rows[::-1],'PR_cold')+'"/>')
for ok in [0,1]:
    a=[r for r in tab('power') if (int(r['within_cap'])==ok or abs(float(r['ratio'])-cap)<1e-7) and float(r['ratio'])>=1.59]
    els.append('<polyline fill="none" stroke="#ffc081" stroke-width="3" stroke-dasharray="'+('none' if ok else '5 5')+'" points="'+points(a,'T_K')+'"/>')
els.append(f'<path stroke="#a8b6c1" d="M{x(cap)} 74V296"/>')
text(x(cap)+10,97,'Above the 593 bar cap',15)
for r in tab('minimum'):
    if float(r['streak'])>0:
        els.append(f'<circle cx="{x(r["ratio"])}" cy="{y(r["minimum_K"])}" r="4" fill="#90def9"/>')
for r in tab('wet'):
    if float(r['cold'])>0:
        els.append(f'<circle cx="{x(cap)}" cy="{y(r["Tin_K"])}" r="3" fill="#a7f1cf"/>')
text(x(cap)+12,166,'Dry gas · 517 to 547 K',18,'#90def9')
text(x(cap)+12,227,'Fog · 502 to 508 K',18,'#a7f1cf')
r=min(tab('power'),key=lambda q:float(q['T_K']))
els.append(f'<circle cx="{x(r["ratio"])}" cy="{y(r["T_K"])}" r="4" fill="#ffc081"/>')
text(x(r['ratio']),252,'482.52 K',17,'#ffc081',anchor='middle')
text(400,343,'Total pressure ratio',16,anchor='middle')
text(26,376,'Dashed line continues the dry power calculation past the pump limit.',16)
text(26,400,'Shading between dew laws. Dots show model limits. Warm metal assumed.',15)
text(26,422,'Geometry SHA-256  '+geometry,11)
els.append('</g></svg>')
(root/'fold.svg').write_text(''.join(els))
