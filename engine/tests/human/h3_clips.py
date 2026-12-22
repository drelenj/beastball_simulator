"""Convert the three live fixture folders to viewer JSON with decision logs."""
import csv
import sys
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'decision'))
from export_play import encode
for name in sys.argv[2:]:
    folder=Path(sys.argv[1])/name
    out=Path('audit/native/cx/h3')/name
    out.mkdir(exist_ok=True)
    for key in ('plays','cases','drill','closest','live_arms','paired','thrown'):
        if not (folder/(key+".csv")).exists(): continue
        data=(folder/(key+'.csv')).read_bytes()
        if data.count(b'\n')>1:
            (out/(key+'.csv')).write_bytes(data)
    plays=list(csv.DictReader((out/'plays.csv').open()))
    if name=='TL1':
        # Interleave goals, boundary and tackles.
        queues=[[x for x in plays if x['end']==kind] for kind in ('goal','boundary','tackle')]
        plays=[r for batch in zip(*queues) for r in batch]
    count=8 if name=='solo' else 12
    with ZipFile(out/'replays.zip','w',ZIP_DEFLATED) as z:
        for p in plays[:count]:
            seed=p['seed']
            d=encode(folder,seed,7 if p['end']=='goal' else 0,1 if name=='solo' else 2,name)
            d['source']['config']='CX-H3 '+name
            for pid in d['trace'][0]['players']:
                assert any(frame['players'][pid]['intent']['decisions'] for frame in d['trace'])
            z.writestr(seed+'.json',json.dumps(d,separators=(',',':'),allow_nan=False)+'\n')
    with ZipFile(out/'replays.zip') as z:
        assert not z.testzip() and len(z.namelist())==count
