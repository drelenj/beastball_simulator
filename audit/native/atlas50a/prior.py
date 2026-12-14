"""Stream the PC4 evidence without checking out the results branch."""
import gzip
import json
import subprocess
import tarfile
from pathlib import Path
from audit.native.atlas.league_table import build
from audit.native.soak.run import schedule

SOURCE='9f274c781e1b465135bf953c40b27990fcab9877'
RUN='49311671244'


def games():
    folder=f'audit/native/soak/results/FINAL4_K10_PC4-{RUN}/games'
    expected={g['id']:g for g in schedule()}
    with subprocess.Popen(['git','archive',SOURCE,folder],stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout,mode='r|') as tar:
            for f in tar:
                if f.name.endswith('.json.gz'):
                    g=json.loads(gzip.decompress(tar.extractfile(f).read()))
                    ref=expected.pop(g['game_id'])
                    assert g['config']=='FINAL4_K10_PC4' and g['teams']==ref['teams'] and g['seed']==ref['seed']
                    yield g
        assert not proc.wait() and not expected


if __name__=='__main__':
    result=build(games(),RUN,True)
    print(result['snaps'],len(result['joint']),result['eb'])
    Path(__file__).with_name('prior-v4.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
