"""Stream the PC5 evidence without checking out the results branch."""
import gzip
import json
import subprocess
import tarfile
from pathlib import Path
from audit.native.atlas.league_table import build
from audit.native.soak.run import schedule

SOURCE='85dbb0967d1d5ad1ff4606d81cf04497f68847ba'
RUN='49394881781'


def games():
    folder=f'audit/native/soak/results/FINAL4_K10_PC5-{RUN}/games'
    expected={g['id']:g for g in schedule()}
    with subprocess.Popen(['git','archive',SOURCE,folder],stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout,mode='r|') as tar:
            for f in tar:
                if f.name.endswith('.json.gz'):
                    g=json.loads(gzip.decompress(tar.extractfile(f).read()))
                    ref=expected.pop(g['game_id'])
                    assert g['config']=='FINAL4_K10_PC5' and g['teams']==ref['teams'] and g['seed']==ref['seed']
                    yield g
        assert not proc.wait() and not expected


if __name__=='__main__':
    result=build(games(),RUN,True)
    print(result['snaps'],len(result['joint']),result['eb'])
    Path(__file__).with_name('prior-v5.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
