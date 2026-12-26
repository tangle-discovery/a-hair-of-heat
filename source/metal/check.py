"""Recheck paired clearance, section demands and vane separation from the archived rows."""
from pathlib import Path
import csv,hashlib
import numpy as np
root=Path(__file__).resolve().parent/'data'
def rows(key):
    with (root/(key+'.csv')).open() as f:return list(csv.DictReader(f))
for prefix,h in [('', '8820a3e913b148183c97a45c8bb9d5e4684b4cda6a0d55608504593dce8405ae'),('show-','5d2c0808ef250157199b76547b39f3b88591a01043db02f11afbb2c62ad71a6b')]:
    assert hashlib.sha256((root/(prefix+'draws.csv')).read_bytes()).hexdigest()==h
    data=rows(prefix+'draws')
    assert [int(z['sample']) for z in data]==list(range(10000))
    if prefix:assert all(x['angle_rad']==y['angle_rad'] and x['playx_mm']==y['playx_mm'] for x,y in zip(data,first))
    else:first=data
    print(prefix or 'numerical', h)
    for case in ['0_0','100_21','115_21','100_27','115_27']:
        a,b=[np.array([float(z['g'+g+'_'+case+'_min']) for z in data]) for g in ['24','32']]
        assert (b>a).all()
        print(case,'closed',sum(a<=0),sum(b<=0),'reopen',sum((a<=0)&(b>0)),'min and max gain mm',min(b-a),max(b-a))
    for z in rows(prefix+'strength4'):
        if z['case']=='base' and float(z['speed'])==1.15 and z['part'] in ['disc','blade']:
            for part in ['Y','U'] if z['part']=='disc' else ['bendY','bendU']:
                margin=float(z[part+'ref_MPa'])/float(z[part+'_MPa'])-1
                assert abs(margin-float(z[part+'_MS']))<1.e-8
                print(z['part'],z['MW_rated'],part,round(margin,5))
    for speed in [1.,1.15]:
        f=speed*27000/60*31
        for power in [21,27]:
            d=min(abs(float(z['Hz'])/f-1) for z in rows(prefix+'modes4') if float(z['speed'])==speed and float(z['MW_rated'])==power and int(z['harmonic'])==12)
            print(speed,power,'closest relative frequency separation',round(d,6))
