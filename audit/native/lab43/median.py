"""Generate the role-wise median starters from the pinned NBL workbook."""
from dataclasses import replace
from hashlib import sha256
from functools import cache
import json
from pathlib import Path
from statistics import median

from openpyxl import load_workbook
from audit.native.soak.run import BOOK, config, FINAL2
from native.nbl_roster import PHYSICAL, NEUTRAL_TECHNICAL, HISTORICAL_BOOK_SHA, K10_BOOK_SHA
from native.roster import load_rows, RATINGS, OPTIONAL_RATINGS
from native.oracle.snapshot import Build

BOOK_SHA = K10_BOOK_SHA
MEDIANS = Path(__file__).with_name('medians.json')
ROLES = ('field','keeper','archer')
BODY = {'height_m':'Height (m)','mass_kg':'Mass (kg)',
        'reach_m':'Arm span (m)','standing_reach_m':'Standing reach (m)'}


@cache
def calculate(path=BOOK):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest not in (BOOK_SHA,HISTORICAL_BOOK_SHA):
        raise ValueError('unexpected league workbook digest')
    book = load_workbook(path,read_only=True,data_only=True)
    records = iter(book['All 712 Players'].values)
    headers = next(records)
    role_rows = {role:[] for role in ROLES}
    for record in records:
        row = dict(zip(headers,record))
        if row['Player ID'] is None:
            continue
        role = {'KPR':'keeper','ARC':'archer'}.get(row['Position'],'field')
        role_rows[role].append(row)
    book.close()
    profiles = {}
    for role,rows in role_rows.items():
        values = {}
        defaults = {}
        for key in dict.fromkeys(RATINGS + OPTIONAL_RATINGS):
            column = PHYSICAL.get(key,key.replace('_',' ').title()+' (rating)')
            if key=='keeper_skill':
                column = 'Goalkeeping (rating)'
            if key=='archery_accuracy' and rows[0].get('Bow Accuracy (rating)') is not None:
                column = 'Bow Accuracy (rating)'
            observed = [row[column] / 100. for row in rows if row.get(column) is not None]
            if observed:
                values[key] = median(observed)
            elif key in RATINGS:
                values[key] = NEUTRAL_TECHNICAL
                defaults[key] = 'explicit workbook fallback'
        for key,column in BODY.items():
            values[key] = median(row[column] for row in rows)
        values['reach_m'] /= 2
        profiles[role] = dict(players=len(rows),values=values,fallbacks=defaults)
    return dict(workbook_sha256=digest,roles=profiles)


def build(seed,*,book=None,switches=()):
    medians = json.loads(MEDIANS.read_text()) if book is None else calculate(book)
    if medians['workbook_sha256'] not in (BOOK_SHA,HISTORICAL_BOOK_SHA):
        raise ValueError('unexpected median roster source')
    rosters = {}
    for side in ('A','B'):
        rows = [dict(medians['roles'][role]['values'],role=role,id=f'{role}-{i:02d}')
                for role,n in zip(ROLES,(18,2,2),strict=True) for i in range(1,n+1)]
        roster = load_rows(rows,side)
        rosters[side] = replace(roster,display_team='MED-'+side)
    cfg = config(rosters,(*FINAL2,*switches))
    if medians['workbook_sha256'] == HISTORICAL_BOOK_SHA:
        cfg = replace(cfg,neutral_snap_hold=False)
    return Build(seed,cfg,rosters)


if __name__=='__main__':
    MEDIANS.write_text(json.dumps(calculate(),sort_keys=True,indent=2)+'\n')
