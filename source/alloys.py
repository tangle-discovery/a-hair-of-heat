"""Coverage for the exhibit only, including parts of unknown gas exposure."""
from pathlib import Path
import json,csv
root=Path(__file__).parent
layout=json.loads((root/'layout.json').read_text())
model=json.loads((root/'geometry/solids.json').read_text())
labels=['Disc','Hub collar','Hub shoulder','Hub seat','Nozzle hub','Nozzle hub lip','Nozzle band','Nozzle band step','Nozzle band shoulder','Shroud','Ring','Liner']
for key,kind in [('fin_count','Fin'),('blade_count','Blade'),('vane_count','Vane')]:
 labels.extend(f'{kind} {i+1}' for i in range(layout[key]))
assert len(labels)==model['solids']
with (root/'alloys.csv').open('w') as f:
 w=csv.writer(f)
 w.writerow(['illustrative_solid','alloy_assumption','temper_assumption','hot_moving_mixture_burn_data','other_evidence_only','geometry_sha256'])
 for label in labels:
    alloy='no data';temper='no data';ref='no data'
    if label.startswith(('Disc','Hub','Shroud','Blade','Fin','Ring')):
        alloy='Monel K-500 (guessed)';temper='age hardened (guessed)'
        ref='https://ntrs.nasa.gov/citations/19930011022'
    elif label=='Liner':alloy='bronze (guessed family, specific alloy unknown)'
    w.writerow([label,alloy,temper,'no data',ref,model['geometry_sha256']])
