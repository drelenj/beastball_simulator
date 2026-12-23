"""Select wins and losses without rerunning a different initial state."""
import csv
import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'decision'))
from export_play import encode

root, out = map(Path, sys.argv[1:])
for rung in ['dodge','TL2','TL2S']:
    with (root/rung/'pair.csv').open() as raw:
        rows = list(csv.DictReader(raw))
    with ZipFile(out/(rung+'.zip'),'w',ZIP_DEFLATED,compresslevel=9) as z:
        for w in (['0.5','1','2'] if rung=='dodge' else ['0']):
            clips = root/'clips'/rung
            if rung=='dodge':
                clips /= f'2-{float(w):.6f}'
            cells = [r for r in rows if r['w']==w and r['n']=='2'
                     and (clips/(r['seed']+'.log')).exists()]
            count = 4 if rung=='dodge' else 12
            picked = [r for r in cells if r["end"]=="drive_clock"][:1]
            for end in ['goal','tackle']:
                picked.extend([x for x in cells if x['end']==end][:min(count//2,count-len(picked))])
            assert {'goal','tackle'} <= {x['end'] for x in picked}
            picked.extend([x for x in cells if x not in picked][:count-len(picked)])
            for r in picked:
                label = f'dodge-w{w}' if rung=='dodge' else rung
                seed = r['seed']
                game = encode(clips,int(seed),7 if r['end']=='goal' else 0,3,label)
                game['source'].update(config='CX-H6 '+label, outcome=r['end'])
                frames = game['trace']
                for pid in frames[0]['players']:
                    assert all('gaze' in f['players'][pid] for f in frames)
                    assert any(f['players'][pid]['intent']['decisions'] for f in frames)
                z.writestr(f"{label}-{seed}-{r['end']}.json",
                           json.dumps(game,allow_nan=False,separators=(',',':')))
        assert len(z.namelist())==12
        print(rung,z.namelist())
