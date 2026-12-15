"""Paired game summaries and descriptor counts for the designer."""
from collections import Counter
from .report import table,counts,q,se,cohort,rate,CARDS


def compare(pc):
    a,b=pc.values()
    print('## Paired sample\n\nPairs are seeds. SE is the sample SD of game deltas divided by two. Rates are in percent, differences in percentage points. Different policies need not call the same cards.\n')
    rows=[]
    records={name:list(cohort(name,g)) for name,g in pc.items()}
    def add(label,series):
        x,y=series
        rows.append([label,se(x),se(y),se([v-u for u,v in zip(x,y,strict=True)])])
    add('Total points per possession',[[sum(g['score'].values())/len(g['box_score']['possessions']) for g in games] for games in (a,b)])
    add('Pass length, m',[[sum(p['length'] for p in g['measurement']['passes'] if p['length'] is not None)/
        sum(p['length'] is not None for p in g['measurement']['passes']) for g in games] for games in (a,b)])
    for branch in ['first','counter','exit']:
        def share(group,seed):
            executed=[r for r in group if r['seed']==seed and r['executed']]
            return 100*sum(r['branch']==branch for r in executed)/len(executed)
        add('Last recorded branch '+branch+', % of executions',[[share(group,i) for i in range(1,5)] for group in records.values()])
    table('Measure/PC7/PC8/PC8 − PC7',rows)
    print('### Script choices, by card\n\nLast branch per executed play. Scans separate. A card can finish with no branch. Per-call points use the snapping team’s play points through the next restart.\n')
    rows=[]
    for arm,group in records.items():
        for name in CARDS:
            plays=[p for p in group if p['name']==name and p['executed']]
            ds=[d for p in plays for d in p['decisions']]
            choices=[d['choice'] for d in ds]
            ended=Counter(p['branch'] for p in plays)
            pts=sum(p['call']['result']['points'][p['call']['team']] for p in plays)
            rows.append((arm,name,len(plays),ended['first'],ended['counter'],ended['exit'],ended['scan'],ended['none'],pts,counts(choices)))
    table('Arm/Card/Executed/First/Counter/Exit/Scan/None/Points/Handler selections',rows)
    print('### Designer recognition in PC8\n\nRepeated labels have distinct cue indices in evaluation order. Recognized cues can subsequently fail execution gates. The first missing input is listed.\n')
    groups={}
    for p in records['PC8']:
        for d in p['decisions']:
            for i,c in enumerate(d['cues']):
                key=(p['name'],d['role'],i+1,c['branch'],c['action'])
                groups.setdefault(key,[]).append(c)
    table('Card/Handler/Index/Branch/Action/True/False/Unknown/Inputs',[
        (*k,sum(c['true'] is True for c in v),sum(c['true'] is False for c in v),
         sum(c['true'] is None for c in v),counts(c['unknown'] for c in v if c['unknown'])) for k,v in sorted(groups.items())])
    print('### Perceived route landmarks\n\nFirst observed crossing counts once per play. The settle test uses the observed position within one metre of the stated spot. These are perceived cuts and settles, separate from observer distances to actual motor targets. No additional route requirements are imposed.\n')
    rows=[]
    for name,role,criterion,test in [
            ('Dagger','D','11 m depth',lambda x,y:x>=11),('Flood','C','9 m depth',lambda x,y:x>=9),
            ('Sail','D','9 m depth',lambda x,y:x>=9),('Screen','E','0.5 m advance',lambda x,y:x>=-.5),
            ('Stick','B','settled at +5, +13',lambda x,y:(x-5)**2+(y-13)**2<=1),
            ('Seam','D','crossed midfield',lambda x,y:y<=0)]:
        for arm,group in records.items():
            observations=[]
            for p in group:
                if p['name']!=name:
                    continue
                samples=[(d['elapsed_ms'],d.get('landmarks',{}).get(role)) for d in p['decisions']]
                samples=[(t,pt) for t,pt in samples if pt]
                if samples:
                    observations.append(next((t for t,pt in samples if test(*pt[:2])),None))
            rows.append([arm,name,role,criterion,len(observations),sum(t is not None for t in observations),q(observations)])
    table('Arm/Card/Role/Test/Seen plays/Reached/First seen ms P10 P50 P90',rows)
