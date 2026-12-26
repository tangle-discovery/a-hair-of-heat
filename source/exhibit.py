from pathlib import Path
import mistune,json,sys,re,csv
from look import build
root=Path(__file__).parent
def write(target):
    source=build(root.parent/'refs/parent.html')
    md=mistune.create_markdown(plugins=['table'])
    details=''
    for f in ['price','paired','rain','extras','solids','metal/progress','seal/progress','crosscheck','balance','blind/misses','blind/opening','second/fit','second/misses','second/opening','second/selection','visual','prior','lineage']:
        if not (root/(f+'.md')).exists():continue
        text=(root/(f+'.md')).read_text()
        if f=='second/fit':text=text.replace('The two new reports remain unopened pending a public link.','This was the model at the time of publication. See the second test for the outcome.')
        if f=='second/selection':text=text.split('**Status at selection**')[0]
        text=re.sub(r'\[([^\]]+)\]\((?!https?://)[^)]*\)',r'\1',text)
        title=text.splitlines()[0].strip('# ')
        if f=='price':details+='<details><summary>Five gaps on one plot</summary>'+(root/'hair.svg').read_text()+'</details>'
        if f=='paired':
            rows=[r for r in csv.DictReader((root/'rain/paired.csv').open()) if r['change']=='one point']
            assert len(rows)==3
            compare='<div class="pairPlot" aria-label="Kelvins saved at fixed ratio and at the dry limit">'
            for r in rows:
                c,d=-float(r['fixed_change_K']),-float(r['dry_change_K'])
                name={'ideal':'Partial pressure','PR':'Peng–Robinson','HEOS':'Helmholtz'}[r['model']]
                compare+=f'<div><strong>{name}</strong><span>{100*d/c:.0f}% left</span></div>'
                for lab,v in [('Old ratio',c),('Keep dry',d)]:
                    compare+=f'<div><span>{lab}</span><i><b style="width:{100*v/6.5:.3f}%"></b></i><span>{v:.2f} K</span></div>'
            details+='<details id=pairRecord><summary>'+title+'</summary>'+compare+'</div>'+md(text.split('\n',1)[1])+'</details>'
            continue
        details+=('<details id=rainRecord>' if f=='rain' else '<details>')+'<summary>'+title+'</summary>'+((root/'rain.svg').read_text()+(root/'fold.svg').read_text() if f=='rain' else '')+md(text.split('\n',1)[1])+'</details>'
    data=(root/'response.json').read_text()
    details+='<p>Layout and stage SHA-256 <code>'+json.loads(data)['geometry']+'</code></p>'
    ui=(root/'ui.html').read_text().replace('__SOLVE__',(root/'price.js').read_text()).replace('__DATA__',data).replace('__BANDS__',(root/'bands.json').read_text()).replace('__DETAILS__',details)
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(source.replace('</body>',ui+(root/'rain.html').read_text().replace('__TRACE__',(root/'rain/trace.json').read_text())+'</body>'))
    assert target.stat().st_size<=7*1024**2
if __name__=='__main__':write(Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'build/index.html')
