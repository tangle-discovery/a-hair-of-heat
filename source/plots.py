"""One chart, common scale and explicit markers, from the same rows as the page."""
import json,html,csv
from pathlib import Path
root=Path(__file__).parent
d=json.loads((root/'bands.json').read_text())
code=json.loads((root/'response.json').read_text())['geometry']
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="780" viewBox="0 0 1200 780" role="img"><title>Calculated change in oxygen turbine inlet temperature</title><rect width="100%" height="100%" fill="#091520"/>']
def t(x,y,v,size=18,c='#dce6eb',a='start'):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="sans-serif" fill="{c}" text-anchor="{a}">{html.escape(str(v))}</text>')
def line(p,c,w=1,dash='',opacity=1):
    s.append(f'<polyline points="{p}" stroke="{c}" fill="none" stroke-width="{w}" stroke-dasharray="{dash or "none"}" opacity="{opacity}"/>')
t(62,64,'A hair of clearance, paid for in kelvins',38)
t(62,104,'Calculated change from 0.24 mm. Thin outlines span all three estimates across 10,000 paired scenarios.',19)
x=lambda g:110+(g-.08)/.32*900
y=lambda v:383-18*v
for v in range(-12,13,2):
    line(f'110,{y(v)} 1010,{y(v)}','#819aab',1,'',.7 if v==0 else .22)
    t(89,y(v)+6,str(v),17,'#9db4c6','end')
t(74,146,'K',17)
for g in [.08,.16,.24,.32,.4]:
    line(f'{x(g)},154 {x(g)},615','#b2c7d5',1,'4,6',.55)
    t(x(g),642,f'{g:.2f}',18,'#b2c7d5','middle')
t(1050,642,'gap, mm')
cols=['#f3a367','#85dcfa','#a9cf93']
for k,kind in enumerate(('redrawn','parent')):
    dash='7,6' if k else ''
    for side in (1,4):
        vals=[(min if side==1 else max)(a[side] for a in z['values']) for z in d[kind]]
        line(' '.join(f"{x(z['g'])},{y(v)}" for z,v in zip(d[kind],vals)),'#aac5da',1.6,dash,.8)
    for j,c in enumerate(cols):
        line(' '.join(f"{x(z['g'])},{y(z['values'][j][0])}" for z in d[kind]),c,3,dash)
    line(f'{82+470*k},723 {146+470*k},723','#fff',3,dash)
    t(160+470*k,730,['Redrawn, ratio 1.75','Inferred original throat'][k])
for j,c in enumerate(cols):
    t(82+330*j,692,['Labyrinth bypass','Restriction with mixing','Static slope transfer'][j],20,c)
t(80,763,'Unproven transfer  ·  geometry SHA-256  '+code,13,'#9db4c6')
if (root/'seal/rematch.csv').is_file():
    with (root/'seal/rematch.csv').open() as f:
        pairs=list(csv.DictReader(f))
    for row in pairs:
        if row['case'].endswith('n6a'):
            for k,key in enumerate(['redrawn_K','original_throat_K']):
                cx=x(float(row['gap_m'])*1000)
                cy=y(float(row[key]))
                s.append(f'<circle cx="{cx}" cy="{cy}" r="{5-k}" stroke="#ffd997" fill="{["#ffd997","#091520"][k]}" stroke-width="2"/>')
    t(989,692,'● ○   Cavity CFD',18,'#ffd997')
    t(989,724,'Solid / open',15,'#ffd997')
s.append('</svg>')
(root/'hair.svg').write_text('\n'.join(s))
