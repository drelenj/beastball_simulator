"""Position-conditional mean interventions for evidence only. Preserve the selection column and bodies."""
from collections import defaultdict
from io import BytesIO
from statistics import mean

from openpyxl import Workbook, load_workbook
from native.nbl_roster import PHYSICAL

GROUPS = {
    'G1': {h.removesuffix(' (rating)') for h in PHYSICAL.values()},
    'G2': {'Tackling','Blocking','Ball Handling','Throw Accuracy','Touch','Catching','Juke','Spin','Hurdle',
           'Stiff Arm','Truck','Archery Accuracy','Bow Accuracy'},
    'G3': {'Vision','Awareness','Clarity','Focus','Reaction','Instinct','Anticipation','Reflex'},
    'G4': {'Playmaking','Passing','Finishing','Evasion','Defending','Zone Coverage','Takedown',
           'In Air Ball Pursuit','Live Ball Pursuit'},
}


GROUPS.update(
    G2a={'Catching'},
    G2b=GROUPS['G2'] - {'Catching'},
    G3a={'Vision', 'Awareness', 'Clarity'},
    G3b=GROUPS['G3'] - {'Vision', 'Awareness', 'Clarity'},
)


def intervene(source, stronger, group):
    """G5 replaces all authored ratings on specialist rows; GA replaces every rating on the stronger team."""
    if group not in {*GROUPS,'G5','GA'}:
        raise ValueError(group)
    orig=load_workbook(source,read_only=True,data_only=True)
    sheet=orig['All 712 Players'].values
    headers=next(sheet)
    rows=list(sheet)
    orig.close()
    cols={n:i for i,n in enumerate(headers)}
    rated={i:n.removesuffix(' (rating)') for i,n in enumerate(headers) if n and n.endswith(' (rating)')}
    by_position=defaultdict(list)
    for r in rows:
        if r[cols['Player ID']]:
            by_position[r[cols['Position']]].append(r)
    averages={(pos,i):mean(vals) for pos,players in by_position.items() for i in rated
              if (vals:=[p[i] for p in players if isinstance(p[i],(float,int))])}
    book=Workbook(write_only=True)
    out=book.create_sheet('All 712 Players')
    out.append(headers)
    for r in rows:
        if r[cols['Franchise']]==stronger:
            r=list(r)
            pos=r[cols['Position']]
            for i,name in rated.items():
                if (group=='GA' or group=='G5' and pos in ('KPR','ARC') or name in GROUPS.get(group,())) and (pos,i) in averages:
                    r[i]=averages[pos,i]
        out.append(r)
    buf=BytesIO()
    book.save(buf)
    buf.seek(0)
    return buf
