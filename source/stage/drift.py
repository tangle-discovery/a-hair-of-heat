"""Test whether additional iterations reduce the oscillation on both gaps.
Use a clean directory. Resume only with unaltered inputs."""
import stage as s
s.build()
def done(name):
    return (s.P(name)/'stats').exists() and s.json.loads((s.P(name)/'stats').read_text())['rc']==0
if not done('nozzle'):s.nozzle()
if not done('realnozzle'):
    s.lut()
    s.realnozzle()
if not done('c24'):s.wheel("c24", s.grids["c"], 3290)
if not done('cbase'):s.wheel("cbase", s.grids["c"], 3200, seed="c24")
for g in [24,32]:
    name='c'+str(g)+'run'
    if not done(name):s.wheel(name,s.grids['c'],6400,g/100000,seed='cbase')
    print(s.history(name).tail(3).to_string(),flush=True)
s.assess("c")
s.summary("c")
