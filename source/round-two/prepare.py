"""Round two only. Work inside a private stage.py run folder. Do not distribute dependencies."""
from decks import *
import argparse,shutil,subprocess,re
ap=argparse.ArgumentParser()
ap.add_argument('key',choices=sizes)
ap.add_argument('--prepare',action='store_true',help='Compile enlarged solver and interpolate seed for this grid')
opts=ap.parse_args()
key=opts.key
i,k,j,n=sizes[key]
case=next(v for v in json.loads((base/'cases.json').read_text())['cases'] if v['key']==key)
assert all(sha((base/key/file).read_bytes())==h for file,h in case['input_sha256'].items())
assert sha(Path(s.__file__).read_bytes())==json.loads((base/'cases.json').read_text())['stage_script_sha256']
# Size upper bounds conservatively for the point indices and both multigrid levels.
limits={'ID':max(64,i+5),'JD':max(1000,2*(3*j+n+1)+50),'KD':max(82,k+5),'MAXKI':max(82,k+5,i+5),
        'IG1':max(32,i//2+6),'KG1':max(41,k//2+6),'IG2':max(25,i//3+6),'KG2':max(21,k//3+6),'JG3':150}
print(key,limits)
def common():
    name=Path('commall-open-20.9')
    b=name.read_bytes()
    assert sha(b)=='3f1866a1978e9284c9e2e8ff1da4f7b1596bdba2b6e5bb4ca92988a61c5ec9b4'
    txt=b.decode('latin1')
    for var,val in limits.items():
        txt,count=re.subn(r'\b'+var+r'=\d+',var+'='+str(val),txt)
        assert count==1
    for line in txt.splitlines():
        if any(re.search(r'\b'+v+r'=',line) for v in limits):
            assert len(line.rstrip())<=72
    return txt.encode('latin1')
if Path('commall-open-20.9').exists():common()
if opts.prepare:
    folder=Path('next-'+key)
    if folder.exists():raise FileExistsError(folder)
    s.build()
    src=Path('multall-open-20.9.f')
    assert sha(src.read_bytes())=='b23a3cdf11e77376a8bb27f97f0c24ead1590c5976a1e676bbe357d47386e395'
    for req in ['cbase/flow_out','props_table.dat']:assert Path(req).is_file(),req
    folder.mkdir()
    shutil.copy(src,folder)
    (folder/'commall-open-20.9').write_bytes(common())
    subprocess.run(['gfortran','-std=legacy','-O3','-mcmodel=medium','-w',src.name,'-o','multall'],cwd=folder,check=True)
    start=Path(s.transfer('cbase','c',key))/'flow_out'
    for name in case['input_sha256']:
        d=folder/name[:-3];d.mkdir()
        shutil.copyfile(base/key/name,d/'input')
        shutil.copyfile(start,d/'flow_out')
        (d/'intype').write_text('N\n')
        (d/'props_table.dat').symlink_to(Path('props_table.dat').resolve())
    print('Prepared only. No case was launched.')
