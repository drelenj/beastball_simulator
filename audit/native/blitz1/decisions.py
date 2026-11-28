"""Apply the preregistered keep/revert rule using full games only."""
from math import sqrt
from statistics import mean, stdev
from .reduce import metrics


def paired_gate(values):
    center=mean(values)
    error=stdev(values)/sqrt(len(values))
    return {'improvement':center,'se':error,'regressed':center < -2*error}


def possession_gap(value):
    return max(80.-value,value-110.,0.)


def evaluate(rows,schedule):
    kept=[]
    decisions=[]
    targets={'C1':'boundary','C2':'boundary','C3':'interceptions'}
    for candidate,target in targets.items():
        ref='+'.join(kept) or 'E1'
        trial='+'.join([*kept,candidate])
        games=[(g,metrics(rows[ref,gid],g),metrics(rows[trial,gid],g)) for gid,g in schedule.items()
               if g['split']=='dev' and (ref,gid) in rows and (trial,gid) in rows]
        if len(games)!=12:
            decisions.append(dict(candidate=candidate,reference=ref,arm=trial,completed=len(games),decision='NOT RUN'))
            continue
        keys=('possessions','boundary','interceptions','clock','attempt_share','strong_margin')
        evidence={}
        for key in keys:
            diffs=[]
            for g,a,b in games:
                if key=='strong_margin' and g['band']=='tight':
                    continue
                if key=='possessions':
                    diff=possession_gap(a[key])-possession_gap(b[key])
                elif key=='attempt_share':
                    diff=b[key]-a[key]
                else:
                    diff=a[key]-b[key]
                diffs.append(diff)
            evidence[key]=paired_gate(diffs)
        primary=evidence[target]
        keep=primary['improvement']>2*primary['se'] and not any(v['regressed'] for v in evidence.values())
        decisions.append(dict(candidate=candidate,reference=ref,arm=trial,completed=len(games),
                              decision='KEEP' if keep else 'REVERT',evidence=evidence))
        if keep:
            kept.append(candidate)
    return kept,decisions

