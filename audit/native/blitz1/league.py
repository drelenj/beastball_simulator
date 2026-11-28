"""Offline E1 testimony, including which measurements the archive cannot support."""
import argparse
import bisect
import csv
import gzip
import io
import json
from collections import Counter, defaultdict
from statistics import mean, median
from openpyxl import load_workbook
from native.ladder import catch_capacity
from .archive import games
from .run import HERE


def material(book):
    wb=load_workbook(book,read_only=True,data_only=True)
    data=wb['All 712 Players'].values
    h=next(data)
    roster={r[h.index('Player ID')]:dict(ovr=r[h.index('OVR 0.422')],catching=r[h.index('Catching (rating)')]/100)
            for r in data if r[h.index('Player ID')]}
    wb.close()
    return roster


def weighted_strength(r,roster,side):
    players=[p for p in r['box']['players'] if p['team']==side and p['role']!='archer']
    minutes=sum(p['live_ms'] for p in players)
    return sum(p['live_ms']*roster[p['player'].split(':',1)[1]]['ovr'] for p in players)/minutes


def text_csv(fields,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fields,lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()


def export(book):
    roster=material(book)
    # Static catch lab: relative speed in m/s, normalized miss .4, Native ball mass .4 kg.
    bands=[('<.60',0,.60),('.60–.69',.60,.70),('.70–.79',.70,.80),('.80+',.80,1.01)]
    catch=[]
    for label,lo,hi in bands:
        skills=[p['catching'] for p in roster.values() if lo<=p['catching']<hi]
        row={'band':label,'players':len(skills)}
        for v in [40,55,70]:
            cap=[catch_capacity(skill,.4,.4) for skill in skills]
            row[str(v)]=mean(1/(1+(.5*.4*v*v/c)**8) for c in cap) if cap else None
        catch.append(row)
    totals = {arm:Counter() for arm in ("A6","E1")}
    clocks=[]
    speeds=[]
    stretches=[]
    pre_exit={}
    for r in games('E1'):
        totals['E1'].update(games=1,box_saves=sum(t['saves'] for t in r['box']['teams']),
                            box_faced=sum(t['shots_faced'] for t in r['box']['teams']),
                            event_saves=r['diagnosis']['keepers']['total']['saves'],event_faced=r['diagnosis']['keepers']['total']['faced'])
        for body_out in r['rb338']['body_outs']:
            for step in body_out['history']:
                if step.get('kind_of_sample')!='decision' or step.get('kind')!='stretch' or not step.get('held_at_decision'):
                    continue
                key=(r['game_id'],body_out['carrier'],step['decision_ms'])
                pre_exit.setdefault(key,dict(game=key[0],player=key[1],decision_ms=key[2],
                    exit_ms=body_out['ms'],x=step['position'][0],y=step['position'][1],
                    speed=step['speed'],defender_m=(step.get('defender') or {}).get('distance'),
                    nearest_line_m=step['true_line_m'],aim_clamped=step.get('selected_aim_clamped'),
                    contact=step.get('contact')))
        possessions=r['box']['possessions']
        gs=r['rb336']['tackles']
        stamps=[t for t,_ in gs]
        live={int(t):elapsed for t,elapsed in r['rb336']['event_times'].items()}
        for i,p in enumerate(possessions):
            if p['end_reason']!='possession_expiry':
                continue
            # Possession ledger has interval starts only. An exact expiry tick is absent.
            end=possessions[i+1]['start_ms'] if i+1<len(possessions) else None
            seen=gs[bisect.bisect_left(stamps,p['start_ms']):bisect.bisect_left(stamps,end)] if end is not None else []
            clocks.append(dict(game=r['game_id'],team=p['team'],start_ms=p['start_ms'],next_start_ms=end,
                witnessed_groundings=len(seen),last_grounding_count_to=seen[-1][1] if seen else None,
                interval_live_ms=live[end]-live[p['start_ms']] if end in live and p['start_ms'] in live else None,
                last_grounding_to_next_possession_live_ms=live[end]-live[seen[-1][0]]
                    if seen and end in live and seen[-1][0] in live else None))
        stretches.append(dict(game=r['game_id'],starts=r['events'].get('stretch_start',0),
                              ends=r['events'].get('stretch_end',0),goals=r['events'].get('stretch_goal',0)))
        # Historical release rows lack a side. An observed intended teammate supplies
        # it only for passes with an arrival witness. Keep unlinked attempts unassigned.
        side={a['id']:a['receiver'][0] for a in r['rb335']['arrivals']}
        for team in 'AB':
            linked=[p['speed'] for p in r['passes'] if side.get(p['id'])==team]
            speeds.append(dict(game=r['game_id'],side=team,team=r['teams']['AB'.index(team)],
                strength=weighted_strength(r,roster,team),n=len(linked),mean_speed=mean(linked) if linked else None,
                median_speed=median(linked) if linked else None,unlinked_both=sum(p['id'] not in side for p in r['passes'])))
    output={}
    output['player_ovr.csv']=text_csv(('id','ovr'),[dict(id=pid,ovr=p['ovr']) for pid,p in sorted(roster.items())])

    for name,rows in [('catch_curve',catch),('archived_expiries',clocks),('archived_stretches',stretches),('pass_speeds',speeds),('archived_stretch_exit_decisions',list(pre_exit.values()))]:
        output[name+'.csv']=text_csv(list(rows[0]),rows)
    text=['# E1 archival diagnostics','',
          'Conditional catch security at normalized miss 0.4, a 0.4 kg ball and the stated relative approach speed. Each of the 712 workbook rows has equal weight. These probabilities apply after a reachable hands encounter.',
          '', '| Catching | Players | 40 m/s | 55 m/s | 70 m/s |','|---|---:|---:|---:|---:|']
    for row in catch:
        text.append(f"| {row['band']} | {row['players']} | "+' | '.join(f"{100*row[str(v)]:.2f}%" if row[str(v)] is not None else '—' for v in [40,55,70])+' |')
    split=median(r['strength'] for r in speeds)
    text+=['',f'Team-game strength split at median minutes-weighted field-plus-Keeper OVR {split:.3f}.',
           '', '| Team-game group | Linked open-play passes | Mean release m/s |','|---|---:|---:|']
    for label,rows in [('lower',[r for r in speeds if r['strength']<split]),('upper',[r for r in speeds if r['strength']>=split])]:
        n=sum(r['n'] for r in rows)
        text.append(f"| {label} | {n} | {sum(r['n']*r['mean_speed'] for r in rows if r['n'])/n:.2f} |")
    text+=['',f"{sum(r['unlinked_both'] for r in speeds if r['side']=='A')} release records have no corresponding arrival witness (including restarts); no side was assigned to these.",
           '',f"{len(clocks)} possessions ended with possession_expiry. Groundings witnessed inside those ledger intervals: {dict(sorted(Counter(c['witnessed_groundings'] for c in clocks).items()))}. Fouls can change the count, so this is a separate measure from the referee's count at expiry.",
           '',f"{sum(x['starts'] for x in stretches)} stretch starts and {sum(x['goals'] for x in stretches)} stretch goals occurred. Each historical game has event totals; it omits the positions, velocities and clamp decisions at most of those starts."]
    text+=['',f"Two-second body-out histories preserve {len(pre_exit)} unique held-ball stretch decisions. Those rows are in archived_stretch_exit_decisions.csv. They describe the selection preceding a body-out; they do not establish a distinct admitted stretch start or its direct outcome."]
    since=[r['last_grounding_to_next_possession_live_ms']/1000 for r in clocks
           if r['last_grounding_to_next_possession_live_ms'] is not None]
    if since:
        text+=['',f"The archived event clocks locate the last grounding and next acquisition for {len(since)} expiry intervals. Their median separation was {median(since):.2f} live seconds. The snap was not timestamped in those records."]
    for r in games('A6'):
        totals['A6'].update(games=1,box_saves=sum(t['saves'] for t in r['box']['teams']),
                            box_faced=sum(t['shots_faced'] for t in r['box']['teams']),
                            event_saves=r['diagnosis']['keepers']['total']['saves'],event_faced=r['diagnosis']['keepers']['total']['faced'])
    text+=['','| Archive | Games | Box saves / faced | Event saves / faced |',
           '|---|---:|---|---|']
    for arm,c in totals.items():
        text.append(f"| {arm} | {c['games']} | {c['box_saves']}/{c['box_faced']} ({100*c['box_saves']/c['box_faced']:.2f}%) | {c['event_saves']}/{c['event_faced']} ({100*c['event_saves']/c['event_faced']:.2f}%) |")
    output['LEAGUE.md']='\n'.join(text)+'\n'
    return output


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('workbook')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    for name,content in export(args.workbook).items():
        path=HERE/name
        if args.check:
            assert path.read_text()==content,path
        else:
            path.write_text(content)
