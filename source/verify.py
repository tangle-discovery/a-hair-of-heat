"""Check the archived gate inputs and forecast locks without installing dependencies."""
from pathlib import Path
import json,csv,hashlib
root=Path(__file__).resolve().parent
def read(path):
    return json.loads((root/path).read_text())
def digest(data):
    return hashlib.sha256(data).hexdigest()
def check(path,want):
    got=digest((root/path).read_bytes())
    if want!=got:raise ValueError(f'{path} mismatch {got} vs {want}')
def need(flag,description):
    if not flag:raise ValueError(description)
for name in ['checksums.txt','second/checksums.txt']:
    for line in (root/name).read_text().splitlines():
        sha,path=line.split(maxsplit=1)
        check(path,sha)
geo=digest((root/'layout.json').read_bytes()+(root/'stage.json').read_bytes())
records=read('records.json')
need([r['gate'] for r in records]==list(range(1,15)),'gate list')
for r in records:
    need(r['geometry_sha256']==geo,'record geometry')
    for path,want in r['hashes'].items():check(path,want)
decks=read('round-two/cases.json')
check('stage/stage.py',decks['stage_script_sha256'])
for sample in decks['cases']:
    for name,want in sample['input_sha256'].items():
        check(Path('round-two')/sample['key']/name,want)
need(read('geometry/solids.json')['geometry_sha256']==geo,'solids')
need(read('headlines.json')['geometry_sha256']==geo,'headlines')
need(read('response.json')['geometry']==geo,'response')
ports=read('ports.json')
need({p['id'] for p in ports}=={'ox_gas_in','ox_gas_out','shaft_out','price'},'ports')
need(all(p['geometry_sha256']==geo for p in ports),'ports geometry')
for name,n in [('engines.csv',10000),('seal/rematch.csv',19),('transfer.csv',6),('rain/paired.csv',24)]:
    with (root/name).open() as f:need(sum(1 for row in csv.DictReader(f))==n,name)
print('Both local locks, fourteen records, input decks, geometry, ports and count checks agree.')
print('These are integrity checks only. Public timing and physical validity require separate evidence.')
