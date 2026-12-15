"""Ordered classification of the filters on PC6 first-read pass candidates."""
from collections import defaultdict,Counter
from math import dist
from .diagnose import ROOT, table, q, gzip, json
from native.cognition_rb3 import PASS_MIN_M,PASS_MAX_M


def main():
    rows=json.load(gzip.open(ROOT/'decisions.json.gz'))
    groups=defaultdict(Counter)
    ranges=defaultdict(list)
    for r in rows:
        role=r['role']
        for branch,t in r['candidates']:
            if branch!='first' or not isinstance(t,str) or t=='give':
                continue
            key=(r['name'],role,t)
            d=r['decision']
            seen=r['seen']
            gap=dist(seen[t][:2],seen[role][:2]) if t in seen else None
            ranges[key].append(gap)
            if d['choice']=='play:CARD:'+t:
                gate='chosen'
            elif r['late']:
                gate='late'
            elif r['pressured']:
                gate='pressure'
            elif t in d['frozen']:
                gate='frozen'
            elif gap is None:
                gate='unseen'
            elif gap<PASS_MIN_M:
                gate='short'
            elif gap>PASS_MAX_M:
                gate='long'
            else:
                gate='other'
            groups[key][gate]+=1
    print('# From a true pass cue to selection, PC6\n')
    print('Count each true first-branch pass predicate once, including secondary handlers. Multiple predicates can be true on one decision. '
          'Assign the first matching column from left to right. These are co-occurring filters, not counterfactual causes. A selected label may also be an exit target. '
          'Other includes earlier options, lane and zone checks and menu competition. Distance percentiles exclude missing tracks. Zero-true predicates are in AUDIT.md.\n')
    labels=['chosen','late','pressure','frozen','unseen','short','long','other']
    table('Card/Role/Target/True/Chosen/Late/Pressure/Frozen/Unseen/<3 m/>30 m/Other/Gap P10 P50 P90',
          [(*k,sum(c.values()),*(c[l] for l in labels),q(ranges[k])) for k,c in sorted(groups.items())])
    print('All targets combined',dict(sorted(sum(groups.values(),Counter()).items())))


if __name__=='__main__':
    main()
