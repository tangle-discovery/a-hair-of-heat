"""Transform Engine Teams' page in place in memory. No embedded copy in source.
Run python look.py [input.html [output.html]]. Original asset rights retained.
"""
from pathlib import Path
import sys,json,hashlib,base64,zlib,urllib.request
D=Path(__file__).resolve().parent
sha='e84120e9e5d99c89568618b4b691bb070abe7c29e7105d1155d1b499d2bdad1e'
url='https://disco.tangle.tools/api/research/post/0616395cf8b34e8f35e0bac9c4dbc22c'
def parent(path):
    if path.is_file():
        data=path.read_bytes()
    else:
        index=json.load(urllib.request.urlopen(url))
        data=urllib.request.urlopen(index['media'][0]['download']).read()
    if hashlib.sha256(data).hexdigest()!=sha:raise RuntimeError('The Engine Teams source differs from the recorded version.')
    return data.decode()
def build(path):
    orig=parent(path)
    packed=json.loads(orig.split('window.ENGINE=')[1].split('</script>')[0].strip(';\n'))
    # Keep the compressed mesh atlas and original disassembly vectors and timing.
    terms=json.loads(zlib.decompress(base64.b64decode(packed['words']),-15))
    model=json.dumps({'pack':packed['pack'],'n':len(terms['at']),'at':terms['at'],'ex':terms['ex']},separators=(',',':'))
    layout=(D/'layout.json').read_text()
    js=orig.split('</script>')[1].split('<script>')[1].split('function gh(i,t){')[0]
    def edit(before,after):
        nonlocal js
        if js.count(before)!=1:raise RuntimeError(before)
        js=js.replace(before,after)
    edit('k = (1. - m.w) * .3, u = smoothstep(0., 1., clamp((uPull - k) / .7','k = (1. - m.w) * .69, u = smoothstep(0., 1., clamp((uPull - k) / .31')
    edit('s?"#24262d":"#ffffff"','"#101b25"')
    edit('s?"#131419":"#eceef1"','"#02050a"')
    edit('s?"#4a4e58":"#a3a5aa"','"#343a44"')
    edit('s?"#2a2c33":"#e4e4e8"','"#43434c"')
    edit('Ut(3,16,"#fff3e2",5,[13,3,6])','Ut(4,18,"#ffe3bd",6.7,[13,5,6]),Ut(7,14,"#bbdbff",4.2,[-8,4,-9]),Ut(18,2,"#fff3e2",5,[2,-3,-8])')
    edit('s?.8:.7','1.2')
    edit('s?1.5:1.2','1.25')
    edit('new Fs("#fff6ea",2.4)','new Fs("#fff2df",2.25)')
    edit('bt.aspect=b/_','bt.aspect=b/_')
    edit('new yt},amt:{value:1}','new yt},amt:{value:1}')
    edit('new yt},rad:{value:ct*.03}' if False else 'rad:{value:ct*.03}','rad:{value:ct*.03}')
    edit('ot={r,scene:M,cam:bt','ot={effect:Mt.uniforms,toner:Bt.uniforms,r,scene:M,cam:bt')
    # Prevent orbit controls from capturing the exhibit gesture.
    edit('it=new Xr(bt,i)','it=new Xr(bt)')
    edit('new Ze(st,ft,{samples:4','new Ze(st,ft,{samples:4')
    motion=(D/'motion.json').read_text() if (D/'motion.json').exists() else '[]'
    body='const previewFrames='+motion+';const sectionDimensions='+(D/'stage.json').read_text()+';\n'+(D/'stage.js').read_text()+'\n'+(D/'scene.js').read_text()
    def inline(name):
        return 'data:image/webp;base64,'+base64.b64encode((D/name).read_bytes()).decode('ascii')
    cover='''<picture id="machineCover" aria-hidden="true"><source media="(max-aspect-ratio:1/1)" srcset="'''+inline("front_mobile.webp")+'''"><img alt="" decoding="sync" fetchpriority="high" src="'''+inline("front.webp")+'''"></picture>'''
    return '''<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; font-src data:">
<title>The price of a hair</title>
<!-- Engine Teams. First engine, geometry atlas, motion records, Three.js bundle and shaders adapted from https://disco.tangle.tools/posts/0616395cf8b34e8f35e0bac9c4dbc22c -->
<style>body,html{margin:0;padding:0;background:#05090e}#machine{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none;cursor:grab}#machine:active{cursor:grabbing}#machine_error{color:#f3ede3;position:absolute;inset:12%;font:18px/1.6 system-ui}#machineCover{position:fixed;inset:0;display:block;pointer-events:none;overflow:hidden;background:radial-gradient(ellipse at 50% 48%,#101b25 10%,#02050a 95%);transition:opacity .28s ease-out}
#machineCover img{position:absolute;left:65.8%;top:49.5%;transform:translate(-65.8%,-49.5%);width:min(160vh,130vw);height:auto;max-width:none;mask-image:linear-gradient(to right,transparent,#000 20%,#000 90%,transparent)}
@media(max-aspect-ratio:1/1){#machineCover img{width:min(100vw,58vh);left:50%;top:56.35%;transform:translate(-50%,-56.35%);mask-image:linear-gradient(to right,transparent,#000 8%,#000 92%,transparent)}}
@media(prefers-reduced-motion:reduce){#machineCover{transition-duration:.01s}}
</style></head>
<body><canvas id=machine aria-label="Engine Teams full-flow engine, with a new oxygen turbine"></canvas><div id=machine_error hidden></div>'''+cover+'''<script>'''+js+'\n;const parentData='+model+',layout='+layout+';\n'+body+'\n})();</script>\n</body></html>'
if __name__=='__main__':
    p=Path(sys.argv[1]) if len(sys.argv)>1 else D.parent/'refs'/'parent.html'
    target=Path(sys.argv[2]) if len(sys.argv)>2 else D.parent/'build'/'scene.html'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(build(p))
    print(target.name,target.stat().st_size)
