"""Keeper's reduction of printed experimental curves. No forecast input."""
import json
from pathlib import Path
out = []
def row(group, case, name, value, uncertainty, source):
    out.append(dict(group=group, case=case, name=name, observed=value,
                    uncertainty=uncertainty if value is not None else None, source=source))
# Mean vertical offsets in pixels after clockwise rotation, and pixels per 0.01 SI
for gap, fig, scale, offsets in [
    (0.13,18,77.9,[159,215]), (0.25,19,77.6,[159,214]),
    (0.51,20,78.9,[165,217.5])]:
    for ratio, offset in zip((1.3,2), offsets):
        row('seal',[gap,ratio],'flow',round(.01*offset/scale,4),.0006,
            f'CR-135307 p. {fig+14} Fig. {fig} smooth')
for T,x in [(523,374.5),(573,469)]:
    row('water',[T,25],'y',round((x-305.5)/339,3),.010,'KfK 5113 p. 17 Fig. 3.11 solid')
# Equivalent torque in N m, corrected air flow kg/s, absolute flow angle degrees
traces = {
    'untwisted': [(40.8,1.149,-40.7),(27.1,1.090,-10.0),(60.0,1.216,-39.7),
                  (17.2,1.064,27.1),(43.4,1.202,-22.8)],
    'twisted':   [(42.1,1.157,-41.3),(28.2,1.090,-10.0),(60.6,1.220,-39.8),
                  (17.4,1.064,26.9),(43.6,1.203,-20.6)]
}
omega={.4:518.9,.7:908.1,1.1:1427.0}
pts=[(.4,1.4),(.7,1.4),(.7,2.2),(1.1,1.4),(1.1,2.2)]
for group, tuples in traces.items():
    curves=dict(zip(pts,tuples))
    i,p=(11,17) if group=='untwisted' else (16,22)
    for speed,w in omega.items():
        for ratio in [1.4,2.2,2.8]:
            torque,flow,angle=curves.get((speed,ratio),(None,None,None))
            eta=du=None
            if torque is not None:
                # Reduce experimental equivalents to percent, as for the NASA performance map
                drop=287*3.5*288.15*(1-ratio**(-2/7))
                eta=100*w*torque/(flow*drop)
                du=round(eta*(.55/torque+.007/flow+.003),1)
                eta=round(eta,1)
            cases=[speed,ratio]
            row(group,cases,'efficiency',eta,du,f'NASA 19740008589 pp. {p}–{p+1} Figs. {i}–{i+1}, reduced')
            row(group,cases,'flow',flow,.007,f'NASA 19740008589 p. {p+1} Fig. {i+1}')
            row(group,cases,'angle',angle,1.5,f'NASA 19740008589 p. {19 if i==11 else 23} Fig. {i+2}')
assert len(out)==62 and sum(v['observed'] is not None for v in out)==38
Path(__file__).with_name('observed.json').write_text(json.dumps(out,indent=2)+'\n')
