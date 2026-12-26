"""Numerical interfaces only. SI. A single-state interval is an exact scenario label."""
from pathlib import Path
import json,csv,hashlib,math
root=Path(__file__).resolve().parent
d=json.loads((root/'response.json').read_text())
h=hashlib.sha256(b''.join((root/f).read_bytes() for f in ['layout.json','stage.json'])).hexdigest()
assert h==d['geometry']
T,z,r,m,rho,dh=d['redrawn']['data'][4]
assert abs(z)<1e-12
p=d['layout']['pout']
omega=2*math.pi*d['layout']['rpm']/60
power=m*dh*(1-d['layout']['bypass'])*d['layout']['turb_eta']
assert abs(power-22791919.735917486)<.01
rows=list(csv.DictReader((root/'hair.csv').open()))
def span(k):
 a=[row for row in rows if row['constraint']==k and float(row['gap_mm'])==.32]
 assert len(a)==3 and all(x['geometry']==h for x in a)
 return [min(float(x['minimum_K']) for x in a),max(float(x['maximum_K']) for x in a)]
def fixed(**kwargs):return {k:[v,v] for k,v in kwargs.items()}
ports=[]
def port(id,kind,side,frame,ranges,uncertainty,origin,test):
 ports.append(dict(id=id,kind=kind,side=side,frame=frame,ranges=ranges,uncertainty=uncertainty,origin=origin,test=test,geometry_sha256=h))
note='Calculated redrawn reference only. Physical uncertainty unknown. Guessed efficiency, bypass and reserves.'
port('ox_gas_in','fluid','in','stationary, upstream total quantities, positive into stage',fixed(p_Pa=p*r,T_K=T,mass_kg_s=m),note,'response.json redrawn zero loss row, layout.json','python reference.py')
port('ox_gas_out','fluid','out','stationary, mixed total quantities, positive out of stage',fixed(p_Pa=p,T_K=486.6675508502646,mass_kg_s=m),note,'reference.log layout Eo, no external bleed','python reference.py')
port('shaft_out','shaft','out','positive work leaving the oxygen turbine about the local axis',fixed(omega_rad_s=omega,power_W=power,torque_Nm=power/omega),note+' Includes the reserve. The separate flow simulation missed this load.','reference.log layout A, layout.json','python ports.py')
port('price','map','out','change in oxygen inlet total temperature for +80 micrometres from 240 micrometres',dict(gap_domain_m=[.00008,.00040],parent_delta_K=span('parent'),redrawn_delta_K=span('redrawn')),'Full scenario extrema from three calculations. Grid test failed. No measured coverage.','hair.csv, price.md, Engine Teams inherited effective throat inferred from cycle point','node sample.js && python ports.py')
(root/'ports.json').write_text(json.dumps(ports,indent=2)+'\n')
