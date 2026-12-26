"""Check independent roots for the same cycle and property functions by nesting scalar solves."""
from boundaries import root,point,potential,brentq,outlet
import csv
from time import process_time
def run():
    start=process_time()
    worst=0.
    for z in csv.DictReader((root/'rain/paired.csv').open()):
        tag=z['model']
        if z['change'] not in ('one point','stage 399168','seal 13191'):continue
        eo=float(z['eta'])
        r=brentq(lambda r:potential(tag,point(r,eo),.05),1.68,2.05,xtol=1.e-9)
        err=point(r,eo)['T']-float(z['dry_K'])
        worst=max(abs(err),worst)
        print(tag,z['change'],'ratio',r,'error K',err,flush=True)
        assert abs(err)<1e-4
        if z['change']=='one point':
            d=point(float(z['base_ratio']))
            g=brentq(lambda g:potential(tag,d,.05,g),0.,.4)
            assert abs(g-float(z['wall_crossover']))<1e-6
            print('wall onset',g,'log S at old ratio after repair',potential(tag,point(d['r'],eo),.05))
    print('worst absolute K',worst,'CPU s',process_time()-start)
if __name__=='__main__':run()
