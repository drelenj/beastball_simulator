"""Freeze the draw using workbook row order for roster-selection ties."""
import hashlib
import json
import random
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean
from openpyxl import load_workbook

BOOK_HASH='47b48af7a19035428d517582370fa1782b542980c783edf3dfb20619cf437fba'
BANDS={'tight':(0,2),'medium':(3,5),'wide':(6,10)}


def draw(book):
    if hashlib.sha256(book.read_bytes()).hexdigest()!=BOOK_HASH:
        raise ValueError('wrong ratings workbook')
    wb=load_workbook(book,read_only=True,data_only=True)
    rows=wb['All 712 Players'].values
    headers=next(rows)
    players=defaultdict(list)
    for row in rows:
        p=dict(zip(headers,row))
        if p['Player ID']:
            players[p['Franchise']].append(p)
    wb.close()
    strength={}
    for name, squad in players.items():
        squad=sorted(squad,key=lambda p:-p['OVR 0.422'])
        field=[p for p in squad if p['Position'] not in ('KPR','ARC')][:11]
        keeper=next(p for p in squad if p['Position']=='KPR')
        strength[name]=mean(p['OVR 0.422'] for p in [*field,keeper])
    pool=list(combinations(sorted(strength),2))
    assert len(pool)==325
    rng=random.Random(20261128)
    result=[]
    for band,(low,high) in BANDS.items():
        eligible=[pair for pair in pool if low<=abs(strength[pair[0]]-strength[pair[1]])<=high]
        for i,(a,b) in enumerate(rng.sample(eligible,6)):
            split='dev' if i<4 else 'holdout'
            result.append(dict(id=f'{split}-{band}-{i%4+1}',teams=[a,b],seed=1,band=band,
                    split=split,strength=[strength[a],strength[b]],stronger='A' if strength[a]>=strength[b] else 'B'))
    return result


if __name__=='__main__':
    print(json.dumps(draw(Path(sys.argv[1])),ensure_ascii=False,indent=2))
