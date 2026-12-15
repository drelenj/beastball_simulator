"""Offline sample tables. Run as python3.13 -m audit.native.atlas50d.revision.report."""
from collections import Counter,defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean,stdev
from audit.native.atlas50d.report import cohort,report_cards,ranges,rate,table,q,counts,CARDS
ROOT=Path(__file__).parent
KEYS=('score','config_digest','trace_hash','state_hash')


def load(arm,seed):
    with gzip.open(ROOT/arm/f'{seed}.json.gz') as f:
        g=json.load(f)
    assert (g['invariants'],g['status'])==('passed','final')
    g['observations']=g.pop('obs')
    return g


def summarize(g):
    b=g['box_score']
    def total(k):
        return sum(t[k] for t in b['teams'])
    plays=g['play_calls']
    return [g['config'],g['seed'],str(list(g['score'].values())),g['players'],len(plays),
            g['decisions'],round(g['wall'],1),round(g['decisions']/g['wall'],2),
            total('possessions'),round(total('points')/total('possessions'),4),total('passes_completed'),
            total('interceptions_thrown'),total('turnovers'),total('minor_fouls'),
            sum(e['event']=='snap_violation' for e in g['official'])]


def branches(calls):
    rows=[]
    for n in [*CARDS,'All']:
        cs=[t for t in calls if t['name']==n or n=='All']
        branches=Counter(t['branch'] for t in cs)
        ds=[d for t in cs for d in t['decisions']]
        prefs=[d for d in ds if d.get('preferred')]
        rows.append([n,len(cs),*(branches[k] for k in ('first','counter','exit','ordinary','scan','none')),
                     len(prefs),sum(d['branch']=='ordinary' for d in prefs)])
    table('Card/Calls/First/Counter/Exit/Ordinary/Scan/None/Preferred decisions/Ordinary won',rows)


def handoffs(group):
    rows=[]
    for g in group:
        starts={e['command_id']:e for e in g['read_handoff'] if e['event']=='handoff_start'}
        done={e['command_id'] for e in g['read_handoff'] if e['event']=='handoff_complete'}
        for k in ('planned','coordinated','opportunity'):
            def band(e):
                speed=e.get('relative_past_mps')
                top=e.get('receiver_top_speed')
                return 'unknown' if not top or speed is None else '<0' if speed<0 else '<25%' if speed<.25*top else '25–50%' if speed<.5*top else '50%+'
            st=[e for e in starts.values() if e.get('kind')==k]
            rows.append([g['seed'],k,len(st),sum(e['command_id'] in done for e in st),counts(band(e) for e in st)])
    table('Seed/Kind/Starts/Completed/Relative speed at start',rows)


def staging(group):
    rows=[]
    for g in group:
        calls=g['play_calls']
        for side,idx in [('offence',0),('offence',1),('defence',0),('defence',1)]:
            label=('formation','play')[idx] if side=='offence' else ('alignment','scheme')[idx]
            print('Seed',g['seed'],label,'shares over',len(calls),'calls\n')
            table('Call/n/Share',[(k,n,f'{n/len(calls):.2%}') for k,n in sorted(Counter(c[side][idx] for c in calls).items())])
        rs=[c for c in calls if c['requested'][0][1]=='READ']
        reads=[c['read'] for c in rs if c.get('read')]
        meets=[m['meet']['relative_share'] for m in reads if m.get('meet')]
        dec=[m.get('decision') or {} for m in reads]
        ids={r['handoff']['command_id'] for r in reads if r.get('handoff')}
        done=[e for e in g['read_handoff'] if e['event']=='handoff_complete']
        rows.append([g['seed'],len(rs),counts(c.get('staging','unknown') for c in rs),len(meets),
                     q(100*x for x in meets),rate(sum(x>=.25 for x in meets),len(meets)),
                     counts(d.get('choice','none') for d in dec),counts(d.get('reason','other') for d in dec if d.get('choice')=='other'),
                     len(ids),sum(e['command_id'] in ids for e in done),counts(e['kind'] for e in done)])
    table('Seed/Requests/Staging/Meets/Relative % P10 P50 P90/≥25%/Decision/Other/Started/Completed/All completions',rows)


def shots(data):
    from math import hypot
    print('## Shots by 5 m band\n')
    print('Distance from ball at release to the attacked goal by team and period. Conversion requires a release goal for the shooting side before another release, control, boundary or restart.\n')
    rows=defaultdict(lambda:defaultdict(list))
    for arm,gs in data.items():
        for g in gs:
            events=g['official']
            for j,e in enumerate(events):
                if e['event']!='release' or e['data']['kind']!='shot':
                    continue
                x,y,_=e['ball']
                gx=100 if (e['data']['player'][0]=='A')==bool(e['period']%2) else 0
                d=hypot(gx-x,y-50)
                goal=False
                for event in events[j+1:]:
                    if event['event']=='goal':
                        goal=event['data']['team']==e['owner'] and event['data']['method']=='release'
                        break
                    if event['event'] in ('boundary','control','release','restart_awarded'):
                        break
                rows[int(d//5)][arm].append(goal)
    table('Metres/PC7 goals/PC8 goals',[(f'{k*5}–{5*k+5}',*(rate(sum(m[a]),len(m[a])) for a in data)) for k,m in sorted(rows.items())])


def main():
    pc={a:[load(a,i) for i in range(1,5)] for a in ('PC7','PC8')}
    eb=[load('EB7',i) for i in (1,2)]
    print('# Open menu sample\n')
    table('Config/Seed/Score/Actors/Called plays/Decisions/Wall s/Decisions per s/Possessions/PPP/Completed passes/INT/Turnovers/Minor fouls/Snap violations',
          [summarize(g) for g in pc['PC7']+pc['PC8']+eb])
    print('Wall time is elapsed inside the observed match. Workers share two CPUs. Event counts above sum both teams.\n')
    for a,group in pc.items():
        print('##',a,'exchanges\n')
        handoffs(group)
        calls=list(cohort(a,group))
        print('## Last recorded branch by requested card\n')
        branches(calls)
        report_cards(a,calls)
    print('## Box turnover types across both teams\n')
    matrices={}
    for a,gs in pc.items():
        matrices[a]=[sum((Counter(t['turnovers_by_type']) for t in g['box_score']['teams']),Counter()) for g in gs]
    rows=[]
    for k in sorted(set().union(*(set(c) for group in matrices.values() for c in group))):
        a,b=([g[k] for g in gs] for gs in matrices.values())
        delta=[y-x for x,y in zip(a,b)]
        rows.append([k,mean(a),mean(b),mean(delta),round(stdev(delta)/2,3)])
    table('Type/PC7 mean/PC8 mean/Change/Paired SE',rows)
    ranges(pc)
    shots(pc)
    print('\n## EB7 calls and READ staging\n')
    staging(eb)
    handoffs(eb)
    print('## Paired changes across four games\n')
    rows=[]
    for idx,k in [(6,'Wall s'),(7,'Decisions per s'),(8,'Possessions'),(9,'PPP'),(10,'Completed passes'),(11,'INT'),(12,'Turnovers'),(13,'Minor fouls')]:
        vals=[[summarize(g)[idx] for g in group] for group in pc.values()]
        d=[b-a for a,b in zip(*vals)]
        rows.append([k,*(round(mean(v),4) for v in vals),round(mean(d),4),round(stdev(d)/2,4)])
    table('Game measure/PC7/PC8/Delta/Paired SE',rows)


def emit(builder):
    from contextlib import redirect_stdout
    from io import StringIO
    with redirect_stdout(StringIO()) as out:
        builder()
    print(out.getvalue().rstrip())


if __name__=='__main__':
    emit(main)
