"""Independently total the two Archer accounts in the full integration witness."""
from collections import Counter, defaultdict


def describe(row):
    events = row['blitz']['budget']
    revised = 'blitz_freeze_budget' in row['config']['rb333']
    credits = defaultdict(Counter)
    minute = defaultdict(Counter)
    shooter = {}
    impact = Counter(x['outcome'] for x in row['blitz'].get('impacts', []))
    for ev in events:
        period = ev['period']
        data = ev['data']
        if revised:
            for arrows, points in ev['balances'].values():
                assert 0 <= arrows <= 5
                assert 0 <= points <= (5 if period <= 4 else 3)
        if ev['event'] == 'arrow_release':
            team = data['player'].split(':', 1)[0]
            shooter[data['arrow']] = team
            credits[period, team]['released'] += 1
        elif ev['event'] == 'rb_arrow_forfeited':
            credits[period, data['ruling']['team']]['illegal'] += 1
        elif ev['event'] in ('blitz_freeze_charge', 'freeze'):
            if revised != (ev['event'] == 'blitz_freeze_charge'):
                continue
            team = data['team'] if revised else shooter[data['arrow']]
            carrier = data['carrier'] if revised else data['was_carrier']
            cost = data['cost'] if revised else 1
            credits[period, team]['carrier' if carrier else 'offball'] += 1
            credits[period, team]['spent'] += cost
            if period <= 4:
                m = max(1, min(10, 1+(600000-ev['remaining_ms'])//60000))
                minute[team][m] += cost
    if revised:
        for (period, team), values in credits.items():
            assert values['spent'] <= (5 if period <= 4 else 3), (period, team, values)
    return credits, minute, impact


def table(rows):
    source = [('E1',rows.get(('E1','ga-s01'))), ('ARCHERY',rows.get(('ARCHERY','ga-s01')))]
    source = [(arm, r) for arm, r in source if r and 'blitz' in r]
    out = ['', '## Garvian–Ala Archer integration game', '',
           '| Arm | Period | Team | Legal releases | Illegal | Carrier freezes | Off-ball freezes | Spent |',
           '|---|---:|---|---:|---:|---:|---:|---:|']
    minutes = []
    for arm, r in source:
        credits, spent, impacts = describe(r)
        periods = sorted({v['period'] for v in r['blitz']['budget']})
        for p in periods:
            for t in 'AB':
                c = credits[p,t]
                out.append(f"| {arm} | {p} | {t} | {c['released']} | {c['illegal']} | {c['carrier']} | {c['offball']} | {c['spent']} |")
        for t in 'AB':
            minutes.append(f"| {arm} | {t} | "+' | '.join(str(spent[t][i]) for i in range(1,11))+' |')
    out += ['', 'The E1 account spends freeze slots. ARCHERY spends freeze points. Minute totals pool regulation periods.',
            '', '| Arm | Team | Min 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |',
            '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|', *minutes]
    if len(source)==2:
        from .reduce import metrics
        assessed=[metrics(r,{}) for _,r in source]
        for values,(_,r) in zip(assessed,source):
            shots=[s for s in r['blitz']['shots'] if 'save' in s]
            values['keeper_event']=100*sum(s['save'] for s in shots)/len(shots) if shots else None
        keys=['possessions','points','attempt_share','interceptions','boundary','clock','keeper_box','keeper_event','cpu_s']
        keys+=sorted({k for m in assessed for k in m if k.startswith(('loss_','scoring_'))})
        out+=['', 'One-game integration comparison. Percentages are percentage points. There is no between-game SE.',
              '', '| Measure | E1 | ARCHERY | Change |','|---|---:|---:|---:|']
        for k in keys:
            old,new=(m.get(k,0.) for m in assessed)
            if old is not None and new is not None:
                out.append(f'| {k} | {old:.2f} | {new:.2f} | {new-old:+.2f} |')
    return out
