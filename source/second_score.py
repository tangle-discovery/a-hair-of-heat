"""Blind transfer only. The second sources never enter the fit."""
import json,hashlib,csv
from pathlib import Path
D=Path(__file__).parent/'second'
for line in (D/'checksums.txt').read_text().splitlines():
    sha,p=line.split()
    assert hashlib.sha256((D.parent/p).read_bytes()).hexdigest()==sha,p
def key(r):return r['group'],*r['case'],r['name']
rows=json.loads((D/'forecast.json').read_text())
read={key(r):r for r in json.loads((D/'observed.json').read_text())}
assert len(rows)==len(read)==33
bycase={}
for row in rows:
    row.update(read[key(row)])
    a=row['observed'];d=row['forecast']
    err=None if a is None else abs(a-d)
    e=err if row['metric']=='absolute' or a is None else err/abs(a)
    def grade(bound):return 'not tested' if e is None else 'pass' if e<=bound else 'miss'
    row.update(abs_error=err,error_scored=e,multiple=None if e is None else e/row['allowance'],grade=grade(row['allowance']),tight=grade(row['strict']))
    if row['group'].startswith('NASA'):bycase.setdefault(tuple(row['case']),[]).append(row)
rows.sort(key=lambda r:-1 if r['multiple'] is None else r['multiple'],reverse=True)
with (D/'misses.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def count(rs):return f"{sum(r['grade']=='pass' for r in rs)} of {sum(r['observed']!=None for r in rs)} covered"
def show(n):return '·' if n is None else f'{n:.6g}'
with (D/'misses.md').open('w') as f:
    def say(*s):print(*s,file=f)
    say('# Second test after a public forecast\n')
    say('The [owner posted the lock](https://disco.tangle.tools/posts/0bdb9ce11521ed631c04dd1b1581af41) on 26 December 2026 at 12:16:43 UTC. The keeper opened the reports at 12:17:15 UTC. Forecast SHA-256 `0f7a2781b4985f5bd3e3bf754bf82ea616a6470dfa5e153a7db372541580aa55`. This tests transfer of a fit to the first trial. No second-trial data were used for fitting. The first public preregistration requirement fails.\n')
    for q in ['flow','efficiency','angle']:
        subset=[r for rs in bycase.values() for r in rs if r['name']==q]
        say('* Turbine',q,'passed',count(subset),'cases.')
    n=sum(all(r['grade']=='pass' for r in rs) for rs in bycase.values())
    nt=sum(all(r['tight']=='pass' for r in rs) for rs in bycase.values())
    say(f'\nThe turbine passed all three limits together at **{n} of 9** requested cases. The stricter limits passed at {nt}. A blank cannot pass.\n')
    say('**Seal result unresolved.** The graph gives mass, while the forecast needs a normalised flow. The equation printed for the discharge coefficient has ambiguous exponents. The table ranks results from the literal printed equation as specified. Its reading allowance excludes the much larger ambiguity. No conversion can establish a pass without confirming the inlet state or intended definition.\n')
    say('Calculated forecasts and bands precede readings from [the two experiments](opening.md). Reading uncertainty is estimated. Cases are speed fraction and pressure ratio, or gap in mm and pressure ratio. Flow units are kg/s for air turbine and s √K/m for seal. Efficiency is percent and angle is degrees. Errors are divided by the locked allowance.\n')
    say('| Test | Case | Quantity | Forecast [band] | Reading ± uncertainty | Error / limit | Grade |\n|---|---|---|---|---|---:|---|')
    for r in rows:
        say('|','seal' if 'ETC' in r['group'] else 'turbine','|',', '.join(map(str,r['case'])),'|',r['name'],'|',show(r['forecast']),f"[{show(r['low'])}, {show(r['high'])}]",'|',show(r['observed'])+' ± '+show(r['uncertainty']) if r['observed'] is not None else 'not on file','|',show(r['multiple']),'|',r['grade'],'|')
    say('\n## How the printed powers change the seal score\n')
    say('Each column shows the absolute relative miss in percent. The limit is 10%. All three readings use the same digitised markers.\n')
    say('| Gap mm | Ratio | Literal | Grouped | Conventional |\n|---|---|---|---|---|')
    for r in csv.DictReader((D/'seal-reduction.csv').open()):
        pred=next(z['forecast'] for z in rows if z['group']=='ETC9-268' and z['case']==[float(r['mm']),float(r['ratio'])])
        say('|',r['mm'],'|',r['ratio'],'|',' | '.join(f'{100*abs(pred/float(r[k])-1):.1f}' for k in ['literal','grouped','St_Venant']),'|')
    say('\nThe test geometry and author definitions are fixed in [selection.md](selection.md). Its SHA-256 is e461f6db6c94afe57262cd6007ea6a5bfcdffc7cc2517143e2111fea78f25ec2.')
