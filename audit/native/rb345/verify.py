"""Compare the pinned workbook to its predecessor, cell by cell."""
from collections import Counter
from hashlib import sha256
from itertools import zip_longest
import json
from statistics import median, stdev

from openpyxl import load_workbook
from native.nbl_roster import DEFAULT_BOOK, HISTORICAL_BOOK, HISTORICAL_BOOK_SHA, K10_BOOK_SHA

BODY_COLUMNS = frozenset(('Height (m)','Height (in)','Height (ft/in)','Mass (kg)','Mass (lb)',
                         'Arm span (m)','Arm span (in)','Standing reach (m)','Standing reach (in)',
                         'Generator version'))
TOLERANCE = {'Mass (kg)':.05,'Arm span (m)':.0005,'Standing reach (m)':.0005}


def verify():
    for path,digest in ((DEFAULT_BOOK,K10_BOOK_SHA),(HISTORICAL_BOOK,HISTORICAL_BOOK_SHA)):
        assert sha256(path.read_bytes()).hexdigest()==digest,path
    old,new = [load_workbook(path,read_only=True,data_only=False)
               for path in (HISTORICAL_BOOK,DEFAULT_BOOK)]
    assert old.sheetnames==new.sheetnames
    primary = 'All 712 Players'
    team_changes = Counter()
    keepers = {}
    matches = []
    notes = []
    for name in old.sheetnames:
        a,b = iter(old[name].values),iter(new[name].values)
        fields,other = next(a),next(b)
        assert fields==other,name
        is_roster = name==primary or (name[:2].isdigit() and 'Player ID' in fields)
        for number,(before,after) in enumerate(zip_longest(a,b,fillvalue=()),2):
            diff = {i for i,(x,y) in enumerate(zip_longest(before,after)) if x!=y}
            if not diff:
                continue
            if len(before)!=len(after):
                assert name=='Method & Canon' and not before,(name,number)
            if not is_roster:
                assert (name=='Method & Canon' and after[0]=='Keeper bodies (5 Dec 2026)'
                        or name=='Morphology Audit' and after[0]=='Note' and diff=={2}
                        and before[2] is None and 'normalized around 10 ft' in after[2]),(name,number)
                notes.append((name,number))
                continue
            original,changed = dict(zip(fields,before)),dict(zip(fields,after))
            pid = original['Player ID']
            assert original['Position']=='KPR' and {fields[i] for i in diff}==BODY_COLUMNS,(name,pid)
            if name==primary:
                assert pid not in keepers
                keepers[pid] = original,changed
            else:
                matches.append((pid,{k:original[k] for k in BODY_COLUMNS},
                                 {k:changed[k] for k in BODY_COLUMNS}))
                team_changes[name] += 1
    old.close()
    new.close()
    assert len(keepers)==len(matches)==58 and len(team_changes)==26
    assert len({pid for pid,_,_ in matches})==58
    for pid,a,b in matches:
        assert all(keepers[pid][0][k]==a[k] and keepers[pid][1][k]==b[k] for k in BODY_COLUMNS)
    heights = [row['Height (m)'] for row,_ in keepers.values()]
    league_median,sd = median(heights),stdev(heights)
    errors = Counter()
    ratio_errors = Counter()
    for before,after in keepers.values():
        h = after['Height (m)']
        actual = 3.048 + .20*(before['Height (m)']-league_median)/sd
        assert abs(h-actual)<=.0005 + 1e-9
        for name,tolerance in TOLERANCE.items():
            expected = before[name]*h/before['Height (m)']
            error = abs(after[name]-expected)
            assert error<=tolerance + 1e-9,(name,error)
            errors[name] = max(errors[name],error)
            ratio_errors[name] = max(ratio_errors[name],error/h)
    ordered = sorted(keepers.values(),key=lambda pair:pair[0]['Height (m)'])
    final_heights = [b['Height (m)'] for _,b in ordered]
    assert final_heights==sorted(final_heights) and max(final_heights)<=3.6576
    return dict(keepers_changed=len(keepers),team_sheets=dict(team_changes),notes=notes,rating_cells_changed=0,
                workbook_sha256=K10_BOOK_SHA,old_height_median=league_median,old_height_sd=sd,
                height_range=[min(final_heights),max(final_heights)],height_median=median(final_heights),
                new_medians={k:median(row[k] for _,row in keepers.values()) for k in TOLERANCE},
                max_rounding_residual=dict(errors),max_ratio_error=dict(ratio_errors))


if __name__=='__main__':
    print(json.dumps(verify(),indent=2,sort_keys=True))
