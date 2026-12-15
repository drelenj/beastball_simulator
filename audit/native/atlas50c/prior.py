"""Stream the PC6 evidence without checking out the results branch."""
import gzip
import json
import subprocess
import tarfile
from pathlib import Path
from audit.native.atlas.league_table import build
from audit.native.soak.run import schedule

SOURCE='ce77103de56f5061159a50c6709c3dc568febc1b'
RUN='49444219309'


def games():
    folder=f'audit/native/soak/results/FINAL4_K10_PC6-{RUN}/games'
    expected={g['id']:g for g in schedule()}
    with subprocess.Popen(['git','archive',SOURCE,folder],stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout,mode='r|') as tar:
            for f in tar:
                if f.name.endswith('.json.gz'):
                    g=json.loads(gzip.decompress(tar.extractfile(f).read()))
                    ref=expected.pop(g['game_id'])
                    assert g['config']=='FINAL4_K10_PC6' and g['teams']==ref['teams'] and g['seed']==ref['seed']
                    yield g
        assert not proc.wait() and not expected


if __name__=='__main__':
    result=build(games(),RUN,True)
    for side,row in result["eb"].items():
        if row["n0"] is None:
            prev=[json.loads(p.read_text())["eb"][side]["n0"] for v in (3,4,5) for p in Path(__file__).parents[1].glob(f"atlas*/prior-v{v}.json")]
            row["n0"]=max(x for x in prev if x is not None)
    print(result['snaps'],len(result['joint']),result['eb'])
    Path(__file__).with_name('prior-v6.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
