"""Page 43 attack boundary cases, both mirrors from the attacking 10."""
import json
from pathlib import Path
from native.rulebook.test_atlas50b import CARDS,PC6
from native.rulebook.test_atlas49d import scene,build,SCHEMA,Fixed
from native.rulebook.formation import lane_intruder,neutral_intruder


def run(name,c,mirror,clock):
    spec=dict(schema=SCHEMA,phase='dead',
              state=dict(period=1,now=60000,live_ms=60000,game_ms=540000,score={'A':0,'B':3},
                         possession_ms=clock,tackle_count=2,owner='A',ends={'A':0.,'B':100.}),
              archer_remaining={team:{'arrows':0,'freezes':0} for team in 'AB'},
              restart=dict(team='A',x=90.,y=50.,kind='scrim',reason='test',rules=dict(tackler='B:field-02')))
    _,d=scene(spec,build=build(1,switches=PC6),record=False)
    p=d.port
    p.atlas.coaches={'A':Fixed((c.form,name,mirror)),'B':Fixed(('BASE','CHECK','ARCHER_DEFAULT'))}
    assert p.m.e.rb_form_restart()
    r=p.atlas.pending
    s=p.m.s
    assert lane_intruder(s,s.restart) is None and neutral_intruder(s,s.restart) is None
    for _ in range(500):
        d.advance()
        if r['attack_card']['end']:
            break
    assert r['attack_card']['end']
    assert not any(e['event']=='snap_violation' for e in p.m.e.log)
    return dict(requested=r['requested'],actual=r['offence'],staging=r['staging'],
                clock=clock,card=r['attack_card'],fallbacks=r['fallbacks'])


if __name__=='__main__':
    rows=[run(n,c,m,t) for n,c in CARDS.items() for m in 'NM' for t in ([3000,100] if c.motion else [3000])]
    Path(__file__).with_name('stress.json').write_text(json.dumps(rows,indent=1,sort_keys=True)+'\n')
