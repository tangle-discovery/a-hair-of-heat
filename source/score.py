from pathlib import Path
import json,hashlib,csv
root=Path(__file__).parent
src=root/'blind'
for line in (root/'checksums.txt').read_text().splitlines():
    h,f=line.split()
    assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h,f
def key(r):return r['group'],tuple(r['case']),r['name']
rows=json.loads((src/'forecast.json').read_text())
obs=json.loads((src/'observed.json').read_text())
read={key(r):r for r in obs}
assert len(set(map(key,rows)))==len(rows)==len(read)==len(obs)==62
tally={}
for r in rows:
    r.update(read[key(r)])
    v=r['observed']
    rel=r['metric']=='relative'
    tol=r['allowance']
    strict={'angle':3,'efficiency':2,'flow':.02}[r['name']] if r['group'].endswith('twisted') else tol
    err=None if v is None else abs(v-r['forecast'])
    dif=err if v is None or not rel else err/abs(v)
    r.update(abs_error=err,relative_error=err/abs(v) if v else None,gate_multiple=dif/tol if v is not None else None,
             verdict='not tested' if v is None else 'pass' if dif<=tol else 'miss',
             strict='not tested' if v is None else 'pass' if dif<=strict else 'miss')
    tally.setdefault(r['group'],{}).setdefault(tuple(r['case']),[]).append(r)
rows.sort(key=lambda r:r['gate_multiple'] if r['gate_multiple']!=None else -1,reverse=True)
with (src/'misses.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
def fmt(x):return '·' if x is None else f'{x:.5g}'
with (src/'misses.md').open('w') as f:
    def emit(*s):print(*s,file=f)
    emit('# How far the forecasts missed\n')
    emit('The largest miss came from',rows[0]['group'],rows[0]['name'],'at',str(rows[0]['case'])+'. Its error was',round(rows[0]['gate_multiple'],2),'times the allowance. The score uses the centre of the published trace and keeps its reading uncertainty visible. No credit for an uncertainty interval merely touching a gate.\n')
    emit('The local forecast lock was 2026-12-26 12:04:20 UTC. The keeper opened the target plots at 12:04:47 UTC after confirming SHA-256 `4291e42f72039e28c07b83782a81550f4ae94b3efbedd50075f13d75841b662a`. No public timestamp is on file.\n')
    for name,group in tally.items():
        n=len(group)
        count=lambda k:sum(all(r[k]=='pass' for r in s) for s in group.values())
        tested=sum(all(r['observed'] is not None for r in s) for s in group.values())
        emit(f'* **{name.capitalize()}** passed {count("verdict")} of {n} requested cases. {tested} have coverage.'+(f' The stricter test passed {count("strict")}.' if 'twisted' in name else ''))
    emit('\nThe map needs all three quantities inside their limits at the same point. Only five of nine points have readable curves per rotor. The primary test needs seven. Twisted is supplementary. The seal needs every case within 10%. Water needs both within 20%. The application near 450 K extends 73 K below the nearest isotherm.\n')
    emit('Case pairs give gap in mm and pressure ratio, temperature in K and pressure in MPa, or speed fraction and total pressure ratio. Seals use s √K/m. Map units are percentage points, kg/s and degrees. Water is mole fraction. Bands are calculated model spreads or guesses. The keeper read experimental curves and calculated efficiency from measured traces. Reading allowances are guesses. See [the sources](opening.md) and [scoring protocol](protocol.md).\n')
    emit('| Rig | Case | Quantity | Forecast [band] | Read ± uncertainty | Error / limit | Grade |\n|---|---|---|---|---|---:|---|')
    for r in rows:
        emit('|',r['group'],'|',', '.join(map(str,r['case'])),'|',r['name'],'|',fmt(r['forecast']),f"[{fmt(r['low'])}, {fmt(r['high'])}]",'|',fmt(r['observed'])+' ± '+fmt(r['uncertainty']) if r['observed'] is not None else 'not on file','|',fmt(r['gate_multiple']),'|',r['verdict'],'|')
    emit('\nShared geometry SHA-256 95f6ebf1e9384297fc30074fcfeccc2f97d1d09fe5997f877bc286200e30d22e. Separate test geometries are fixed by [conditions](conditions.md) in the commitment.')
