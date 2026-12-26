"""Extract paired complete prints. Call from the working folder used by drift.py."""
import stage as s
import sys
from pathlib import Path
import re
n=int(sys.argv[1]) if len(sys.argv)>1 else 4000
assert n>0 and n%200==0
def extract(name):
    p=Path(name)
    section=Path('slice'+name)
    section.mkdir(exist_ok=True)
    raw=p.joinpath('out').read_text()
    end=list(re.finditer('TOTAL FRICTIONAL WORK DONE ON ALL THE SHROUDS.*',raw))[n//200-1]
    section.joinpath('out').write_text(raw[:end.end()]+'\n')
    log=p.joinpath('stage.log').read_text()
    last=re.findall(r'.*STEP\s*'+str(n)+'AT.*',log)[-1]
    section.joinpath('stage.log').write_text(last+'\n')
    return s.history(str(section))
s.history0=s.history
def read(name):
    s.history=s.history0
    try:return extract(name)
    finally:s.history=read
s.history=read
pair=s.pairprice('c')
for name in ['slicec24run','slicec32run']:
    print(name,s.history0(name).tail(5).to_string())
