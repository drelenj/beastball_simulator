"""Stream the join for review. Do not pass the result back to the engine."""
from collections import Counter
from bisect import bisect_left
from .report import ROOT,load,gzip,json,table,counts
import sys


def choices(arm,seed):
    row=load(arm,seed)
    outcomes={cmd:(status,ms) for cmd,status,ms in row['outcomes']}
    events=row['official']
    times=[e['t_ms'] for e in events]
    assert times==sorted(times)
    with gzip.open(ROOT/arm/f'{seed}.choices.gz') as src:
        for raw in src:
            ms,pid,restart,family,target,aim,speed,uid,menus,evidence=json.loads(raw)
            motor=outcomes.get((uid or '')+'/command')
            # Only attach an official play to a resolved throw or exchange.
            # Matching by the next event alone can join a different handler.
            matched=[]
            if motor and motor[0] in ('released','handoff_complete'):
                for j in range(bisect_left(times,motor[1]),len(events)):
                    e=events[j]
                    if not matched:
                        if e['t_ms']!=motor[1]:
                            break
                        if e['event']=='handoff_complete' and e['data'].get('command_id')==uid+'/command':
                            matched.append(e['id'])
                            break
                        if e['event']=='release' and e['data'].get('player')==pid:
                            matched.append(e['id'])
                    elif e['event'] in ('boundary','control','goal','restart_awarded','release'):
                        matched.append(e['id'])
                        break
            yield dict(config=row['config'],seed=seed,t_ms=ms,actor=pid,restart=restart,
                       intent=(family,target,aim,speed,uid),menus=menus,observations=evidence,
                       motor=motor,official_ids=matched)


def summary():
    print('# Decision and result linkage\n')
    print('One row per game. Motor counts cover throws, shots and handoffs at a live carrier menu. No result means the port did not resolve a command for that intent. The join leaves unknowns empty.\n')
    rows=[]
    for arm in ('PC7','PC8','EB7'):
        for seed in range(1,3 if arm=='EB7' else 5):
            actors=set()
            plays=set()
            n=carrier=linked=0
            motors=Counter()
            for r in choices(arm,seed):
                actors.add(r['actor'])
                if r['restart']:
                    plays.add(r['restart'])
                n+=1
                if any(m[0]=='carrier' for m in r['menus']):
                    carrier+=1
                    if r['intent'][0] in ('pass','shoot','handoff'):
                        motors[(r['motor'] or ['unknown'])[0]]+=1
                        linked+=bool(r['official_ids'])
            rows.append((arm,seed,n,len(actors),len(plays),carrier,counts(motors.elements()),linked))
    table('Config/Seed/Decisions/Players/Distinct active play IDs/Carrier menus/Transfer and shot commands/Joined to event',rows)


if __name__=='__main__':
    from .report import emit
    if len(sys.argv)>1:
        for row in choices(sys.argv[1],int(sys.argv[2])):
            print(json.dumps(row))
    else:
        emit(summary)
