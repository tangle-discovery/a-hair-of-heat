"""Small parsing and physics smoke check with the round-one binary and cbase."""
import decks as d
s=d.s
for rough in [0,1]:
    name='roughcheck'+str(rough)
    p=s.P(name)
    p.mkdir(exist_ok=True)
    (p/'flow_out').write_bytes(s.P('cbase/flow_out').read_bytes())
    print(s.solve(name,d.cards(s.grids['c'],240,rough,200)))
    log=(p/'out').read_text()
    assert 'SHROUD LEAKAGE DATA' in log
    if rough:
        cards=[list(map(float,v.split('microns')[-1].split())) for v in log.splitlines() if 'Surface Roughnesses in microns' in v]
        print('roughness um',cards)
        assert cards==[[0.,0.,0.,0.],[0.,0.,1.,1.]]
    print(s.history(name).to_string())
