"""Build a separate illustrative seal variant. Shared gas states, new gap loss."""
from pathlib import Path
import subprocess,sys,shutil,json,hashlib,argparse
root=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('fins',type=int)
ap.add_argument('dest',type=Path)
args=ap.parse_args();N=args.fins
if N<1:ap.error('Need at least one fin')
d=args.dest.resolve()
d.mkdir(exist_ok=True,parents=True)
layout=json.loads((root/'layout.json').read_text())
stage=json.loads((root/'stage.json').read_text())
layout['fin_count']=N
if N>4:stage['fin_pitch']=min(stage['fin_pitch'],18/(N-1))
if stage['fin_pitch']<=1.3:ap.error('These illustrative fin bases would touch. No tested variant at this count.')
for f in ['motion.json','front.webp','front_mobile.webp','scene.js','stage.js','ui.html','look.py','sample.js','price.js','exhibit.py','plots.py','export.mjs','rain.html','profiles.mjs','solids.py','extras.md','rain.svg','fold.svg','rain.md','paired.md','balance.md','crosscheck.md','lineage.md','prior.md']:
    shutil.copy2(root/f,d/f)
for folder in ['blind','second']:
    shutil.copytree(root/folder,d/folder,dirs_exist_ok=True)
(d/'rain').mkdir(exist_ok=True)
shutil.copy2(root/'rain/paired.csv',d/'rain/paired.csv')
shutil.copy2(root/'rain/trace.json',d/'rain/trace.json')
def write(f,x):(d/f).write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
write('stage.json',stage);write('layout.json',layout)
r=json.loads((root/'response.json').read_text())
old=r['geometry']
new=hashlib.sha256((d/'layout.json').read_bytes()+(d/'stage.json').read_bytes()).hexdigest()
r.update(layout=layout,stage=stage,geometry=new)
write('response.json',r)
def patch(f,old,new):
    s=(d/f).read_text()
    assert old in s
    (d/f).write_text(s.replace(old,new))
# Place the reference strand on a real tip even with an even number of fins.
if N%2==0:
    patch('stage.js','hair.visible=false;', 'hair.position.z=dim.fin_pitch/2;hair.visible=false;')
    patch('scene.js','look=focus.addScaledVector','focus.z+=sectionDimensions.fin_pitch/2*macro;look=focus.addScaledVector')
    patch('scene.js','project(0,layout.seal_radius*1000+mm,0)','project(0,layout.seal_radius*1000+mm,sectionDimensions.fin_pitch/2)')
    patch('ui.html','seal_radius*1000+s.gap,0','seal_radius*1000+s.gap,DATA.stage.fin_pitch/2')
patch('ui.html','<small>Oxygen turbine</small>',f'<small>Oxygen turbine · {N} fins</small>')
for f in ['rain.md','paired.md','balance.md','extras.md']:
    txt=(d/f).read_text().split('\n',1)
    (d/f).write_text(txt[0]+' (reference stage)\n'+txt[1])
def run(*cmd):
    subprocess.run(cmd,cwd=d,check=True)
run('node','sample.js')
run(sys.executable,'plots.py')
bands=json.loads((d/'bands.json').read_text())
txt=[f'# Calculated variant with {N} fins', '', 'The temperature response comes from the original shaft model. The first two gap estimates use the new tooth count. The static transfer has no fin count term. The datum bypass remains the same guess. All flow fields, rain and metal evidence concern the reference stage only.','', '| Constraint | Full spread for one hair |','|---|---|']
for k in ['parent','redrawn']:
    v=bands[k][3]['values']
    txt.append(f'| {k} | {min(x[1] for x in v):.3f} to {max(x[-1] for x in v):.3f} K |')
txt+=['','Geometry SHA-256 is '+new+'. Original response hash for the reference geometry is '+old+'.','', (root/'price.md').read_text().split('## The finest')[0].split('* Labyrinth.')[1].replace('Use three teeth, guessed 6 mm pitch',f'Use {N} teeth, guessed {stage["fin_pitch"]} mm pitch')]
(d/'price.md').write_text('\n'.join(txt))
patch('exhibit.py',"root.parent/'refs/parent.html'",repr(str(root.parent/'refs/parent.html')))
patch('exhibit.py','source=build(', 'source=build(Path(')
patch('exhibit.py',"parent.html')","parent.html'))")
run(sys.executable,'exhibit.py','index.html')
run(sys.executable,'solids.py')
