from collections import Counter
from types import SimpleNamespace

from audit.native.lab43 import run as lab43
from audit.native.lab46.contact import ContactObserver
from audit.native.lab46.run import run, schedule


def test_schedule_pairs_every_shared_cell_and_keeps_the_requested_extras():
    full = set(schedule())
    assert Counter(item[1] for item in full) == {'OLD':5900, 'NEW':11600}
    for scenario,arm,offense,defense,mirror,seed in full:
        if arm=='OLD':
            assert (scenario,'NEW',offense,defense,mirror,seed) in full
        assert not (offense=='JET' and scenario!='R-opp10')
        assert not (defense=='BASE_ZONE' and scenario in ('R-opp20','R-opp10'))
    assert len(set(schedule(True))) == 196


def test_contact_observer_counts_grounding_outcomes_and_samples_brace_at_strip():
    observer = ContactObserver()
    rows = []

    def event(kind, when, **data):
        rows.append(dict(event=kind,t_ms=when,id=len(rows),data=data))

    carrier = SimpleNamespace(native_intent=SimpleNamespace(contact='brace'))
    engine = SimpleNamespace(log=rows,s=SimpleNamespace(players={'A:p':carrier}),
                             strip=lambda actor,target:event('strip',32,actor=actor,target=target))
    observer.attach(engine)
    event('c3_hold_end',19,actor='B:q',target='A:p',start_ms=1.1,end_ms=18.2)
    event('c3_hold_end',29,actor='B:q',target='A:p',start_ms=20.1,end_ms=28.7)
    event('tackle_count',29,actor='B:r',target='A:p')
    event('block_engaged',30,blocker='A:s',target='B:t')
    event('block_shed',31,blocker='A:s',target='B:t',outcome='shed',duration_ms=1)
    engine.strip('B:q','A:p')
    carrier.native_intent = None
    engine.strip('B:q','A:p')
    event('foul',33,reason='blindside')
    event('foul',34,reason='zone_unmarked')
    result = observer.summary(rows)['contact']
    assert len(result['broken_tackles']) == 1
    assert result['broken_tackles'][0]['t_ms'] == 19
    assert result['blocks_engaged'] == 1 and result['block_outcomes'] == {'shed':1}
    assert result['block_durations_ms'] == [1]
    assert result['strips_with_brace'] == result['strips_without_brace'] == 1
    assert result['fouls'] == {'blindside':1,'zone_unmarked':1}
    assert result['illegal_contact_fouls'] == {'blindside':1}


def test_old_observer_keeps_lab43_trace_and_state():
    key = ('R-50','BLOCK','MAN','N',1)
    previous = lab43.run(*key)
    observed = run(key[0],'OLD',*key[1:])
    assert all(previous[k]==observed[k] for k in ('trace_hash','state_hash','config_digest'))
    assert observed['contact']['contact_decisions'] == 0
