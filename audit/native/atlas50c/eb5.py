"""READ admissions from the two 50b seed records, joined to command outcomes."""
from collections import Counter
from .diagnose import game,table,counts,q


def report():
    rows=[]
    reasons=[]
    for seed in (1,2):
        g=game('../atlas50b/eb',seed)
        calls=g['play_calls']
        reads=[p for p in calls if p['requested'][0][1]=='READ']
        choices=Counter((p['read']['decision'] or {}).get('choice') for p in reads)
        decisions=[p['read']['decision'] for p in reads if p['read']['decision']]
        meets=[p['read']['meet'] for p in reads if p['read']['meet']]
        rs=[d['reason'] for d in decisions if d['choice']=='other']
        reasons+=rs
        ids={p['read']['handoff']['command_id'] for p in reads if p['read']['handoff']}
        done=[e for e in g['read_handoff'] if e['event']=='handoff_complete']
        rows.append((seed,len(calls),len(reads),counts(p['staging'] for p in reads),len(meets),
                     choices['give'],choices['keep'],choices['other'],choices[None],
                     len(ids),sum(e.get('command_id') in ids for e in done),counts(rs),
                     q(100*m['relative_share'] for m in meets),sum(m['relative_share']>=.25 for m in meets),
                     counts(e['kind'] for e in done)))
    print('## EB5 READ staging and resolution\n')
    table('Seed/All calls/Requested/Staging/Meets/Give/Keep/Other/No decision/Started/Completed/Other reasons/True relative % P10 P50 P90/≥25%/All completions',rows)
    print('Other reasons across games',counts(reasons))
    print('\nThe only give (seed 2, 3,822,580 ms) started and was rejected out of reach 65 ms later. '
          'The 27 completions in four team-games came from 22 opportunity and five coordinated exchanges. '
          'The 7.9 league figure is not the two-game completion rate. Under sheet staging, jet_ready tests arrival at the staging target '
          'without a minimum approach speed. Actual speed at the meet is separate from the carrier’s perceived eligibility.\n')


if __name__=='__main__':
    report()
