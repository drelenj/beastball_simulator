"""Compare full replay identities against the frozen pre-RB-3.41 records."""
import gzip
import json
import subprocess
from pathlib import Path

from audit.native.blitz1.gatecheck import KEYS, fixture
from audit.native.blitz1.run import HERE

ROOT = Path(__file__).parent
BASE = '5271537'
FINAL2_ARCHIVE = '1f78f5c00ca72b3d0d202e45fa72d8257a1fff31'
SOAK = 'audit/native/soak/results/FINAL2-47190760661/games/'


def git_game(ref, path):
    return json.loads(gzip.decompress(subprocess.check_output(['git','show',f'{ref}:{path}'])))


def verify():
    final2 = git_game(FINAL2_ARCHIVE, SOAK+'ga-s01.json.gz')
    checks = [
        ('E1_REPEAT-ga-s01', fixture('audit/native/rb339/evidence/E1-0-1.json.gz')),
        ('FINAL-ga-s01', git_game(BASE, 'audit/native/blitz1/raw/ARCHERY-ga-s01.json.gz')),
        ('FINAL2-ga-s01', final2),
    ]
    ref=HERE/'raw'/'FINAL2-dev-tight-1.json.gz'
    if ref.exists():
        checks.append(('FINAL2_REPEAT-dev-tight-1', json.loads(gzip.decompress(ref.read_bytes()))))
    checks += [
        ('FINAL2-dev-wide-1', git_game(FINAL2_ARCHIVE, SOAK+'r080-s1.json.gz')),
        ('FINAL2-dev-wide-1-seed2', git_game(FINAL2_ARCHIVE, SOAK+'r080-s2.json.gz')),
        ('FINAL2-holdout-medium-2', git_game(FINAL2_ARCHIVE, SOAK+'r071-s1.json.gz')),
        ('FINAL2-holdout-wide-2', git_game(FINAL2_ARCHIVE, SOAK+'r073-s1.json.gz')),
    ]
    results={}
    for name,expected in checks:
        p=HERE/'raw'/f'{name}.json.gz'
        if not p.exists():
            results[name]={'status':'NOT RUN'}
            continue
        actual=json.loads(gzip.decompress(p.read_bytes()))
        values={k:actual[k] for k in KEYS}
        results[name]={'status':'PASS' if all(values[k]==expected[k] for k in KEYS) else 'FAIL',**values}
    for arm in ('FINAL2_C6A','FINAL2_C6B'):
        p=HERE/'raw'/f'{arm}-ga-s01.json.gz'
        results[arm] = ({k:r[k] for k in KEYS} if p.exists() and (r:=json.loads(gzip.decompress(p.read_bytes())))
                        else {'status':'NOT RUN'})
    (ROOT/'identities.json').write_text(json.dumps(results,indent=2)+'\n')
    return results


if __name__=='__main__':
    assert all(r.get('status')!='FAIL' for r in verify().values())
