"""Render the in-motion fallback views from the live scene, without labels."""
from pathlib import Path
import base64,json,shutil,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
dest=root/'motion'
dest.mkdir(exist_ok=True)
url=Path(sys.argv[1]).resolve().as_uri()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 p=b.new_page(viewport={'width':1040,'height':712})
 p.on('pageerror',lambda e:print('ERROR',e,flush=True))
 p.add_init_script('window.captureFrames=true')
 p.goto(url)
 p.evaluate('new Promise(r=>window.wheel?r(1):addEventListener("wheelready",()=>r(1)))')
 for j in range(25):
    path=dest/('%02d.webp'%j)
    if path.exists():continue
    img=p.evaluate('''j=>{
      wheel.set({open:j*.78/24});wheel.draw();
      let src=document.querySelector('#machine'),dst=document.createElement('canvas');
      dst.width=dst.height=640;let k=src.width/1040,w=640;
      dst.getContext('2d').drawImage(src,(1040*.658-w/2)*k,(712*.495-w/2)*k,w*k,w*k,0,0,w,w);
      let e=wheel.engine,m=e.move,i=441*4,box=e.box(441),t=(1-m[i+3])*.69,f=Math.max(0,Math.min(1,(j/24-t)/.31)),s=f*f*(3-2*f);
      let c=wheel.project(...['x','y','z'].map((v,k)=>(box.min[v]+box.max[v])/2+m[i+k]*s));
      return [dst.toDataURL('image/webp',.81),c[0]-1040*.658,c[1]-712*.495]
    }''',j)
    data=base64.b64decode(img[0].split(',')[1])
    print(j,len(data),img[1:],flush=True)
    path.write_bytes(data)
    path.with_suffix('.json').write_text(json.dumps(img[1:]))
 b.close()
frames=[]
for j in range(25):
 f=dest/('%02d.webp'%j)
 frames.append([*json.loads(f.with_suffix('.json').read_text()),base64.b64encode(f.read_bytes()).decode('ascii')])
(root/'motion.json').write_text(json.dumps(frames,separators=(',',':')))
