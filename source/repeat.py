"""Rebuild headline calculations. Work in a copy to preserve the original record."""
import os,sys,subprocess,hashlib,shutil,csv,json,time,argparse
from pathlib import Path
base=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--tables',action='store_true',help='Use archived thermodynamics and recompute the spread and checks only')
ap.add_argument('--resume',action='store_true',help='Resume an interrupted run with unchanged sources and initial data')
ap.add_argument('--dest',type=Path,default=base.parent/'repeat-run')
a=ap.parse_args()
dest=a.dest.resolve()
if dest.is_relative_to(base):raise ValueError('Use a destination outside the source tree')
src=dest/'source'
copy=[p for p in sorted(base.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'motion' not in p.parts and '.git' not in p.parts and p.name not in ('records.json','manifest.sha256')]
sha=hashlib.sha256()
for p in copy:
 sha.update(str(p.relative_to(base)).encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
key=sha.hexdigest()+str(a.tables)
if not a.resume:
 dest.mkdir(parents=True,exist_ok=False)
 for p in copy:
    q=src/p.relative_to(base);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
 (dest/'stamp').write_text(key)
else:
 assert (dest/'stamp').read_text()==key,'Refusing to mix different versions'
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
def run(file):
 stem=file.replace('/','-')
 marker=dest/(stem+'.ok')
 if marker.exists():return
 print(file,flush=True);t=time.monotonic()
 cmd=['node' if file.endswith('.js') else sys.executable,file]
 with (dest/(stem+'.log')).open('w') as log:subprocess.run(cmd,cwd=src,check=True,stdout=log,stderr=subprocess.STDOUT)
 marker.write_text(str(time.monotonic()-t))
for f in ['score.py','second_score.py','benchmark.py','metal/check.py']:run(f)
if not a.tables:
 for f in ['reference.py','response.py','extras.py','rainpath.py','boundaries.py','moments.py','delay.py','fog.py','paired.py','pair_check.py']:run(f)
for f in ['sample.js','plots.py','rainplot.py','ports.py']:run(f)
sys.path.insert(0,str(src))
import benchmark as b
r,t=b.corner()
d=json.loads((src/'response.json').read_text())
report=dict(geometry_sha256=d['geometry'],mode='archived cycle tables' if a.tables else 'fresh cycle',
            rd_MW=b.rd(),corner_K=t,point_fixed_K=t-b.temp(r,eta=.79),point_dry_K=t-b.corner(.79)[1],
            inferred_inlet_K=d['parent']['center'],redrawn_inlet_K=d['redrawn']['center'])
def rows(name):
 with (src/name).open() as f:
    data=list(csv.DictReader(f))
 assert data
 for row in data:assert row.get('geometry',row.get('geometry_sha256'))==d['geometry']
 return data
def span(data,key):
 v=[float(z[key]) for z in data];return [min(v),max(v)]
report.update(json.loads((src/'ports.json').read_text())[-1]['ranges'])
report['dry_K']=span([z for z in rows('rain/minimum.csv') if float(z['streak'])>0],'minimum_K')
report['wet_K']=span([z for z in rows('rain/wet.csv') if float(z['cold'])>0],'Tin_K')
report['delay_K']=span([z for z in rows('rain/delayed_min.csv') if float(z['cold'])>0],'T_K')
report['wall025_K']=span([z for z in rows('rain/drywall.csv') if float(z['conductance_ratio'])==.25],'power_K')
report['kinetic_loss_K']=span(rows('rain/kinetic_cost.csv'),'cost')
report['surface_K']={z['phase']:float(z['wall_K']) for z in rows('rain/surface.csv') if float(z['streak'])==.05 and float(z['conductance_ratio']) in [0,.1,2]}
repair=[z for z in rows('rain/paired.csv') if z['change']=='one point']
assert len(repair)==3
for key in ('fixed_change_K','dry_change_K','retained','wall_crossover'):
 report['repair_'+key]=span(repair,key)
p=rows('penalties.csv')
assert len(p)==78 and len(rows('engines.csv'))==10000
report['extras_K']={k:span([z for z in p if z['constraint']+'_'+z['change']+(z['dose'] if z['change']=='boost_bar' else '')==k],'delta_K') for k in sorted({z['constraint']+'_'+z['change']+(z['dose'] if z['change']=='boost_bar' else '') for z in p})}
result=json.dumps(report,indent=2)+'\n'
(dest/'headlines.json').write_text(result)
print(result)
for k,pair in [('parent_delta_K',[.18,3.46]),('redrawn_delta_K',[.23,5.82]),('dry_K',[517,547]),('wet_K',[502,508])]:
 assert [round(x,2 if 'delta' in k else 0) for x in report[k]]==pair,(k,report[k])
assert round(report['point_fixed_K'],2)==6.24 and round(report['point_dry_K'],2)==1.08
