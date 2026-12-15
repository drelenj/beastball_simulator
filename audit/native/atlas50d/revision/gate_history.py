"""Identity audit. Read the baseline pins from Git and the current refs from disk."""
import json
import subprocess
from .report import ROOT,table
from audit.native.soak.run import CONFIGS,K10_IDENTITIES

BASE='1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce'


def check():
    path='audit/native/soak/identities-k10.json'
    pins=json.loads(K10_IDENTITIES.read_text())
    old=json.loads(subprocess.check_output(('git','show',BASE+':'+path)))
    assert old=={k:pins[k] for k in old}
    statuses={}
    for p in (ROOT/'history').glob('*.txt'):
        statuses[p.stem]=p.read_text().strip()
    lines=(ROOT/'preflight.txt').read_text().splitlines()
    statuses.update(zip(lines[::2],lines[1::2]))
    rows=[]
    for key,ref in old.items():
        alias=key
        if key=='FINAL3_K10_RH':
            alias='FINAL4_K10'
            assert CONFIGS[key]==CONFIGS[alias]
            assert pins[alias]==ref
        if key not in CONFIGS:
            status='Archive only'
        else:
            log=statuses[alias]
            assert log.startswith('PREFLIGHT ')
            status=log.split()[1]
            if key=='FINAL2_K10_CL':
                assert CONFIGS[key]==CONFIGS['FINAL3_K10']
                assert log.replace('FAIL','PASS')==statuses['FINAL3_K10']
            else:
                assert status=='PASS' and ref['trace_hash'] in log
        rows.append((key,ref['score']['A'],ref['score']['B'],ref['trace_hash'][:12],alias if key in CONFIGS else '—',status))
    print('# Existing K10 identities\n')
    print(f'Compared {len(rows)} rows with {BASE}. All stored rows are identical. Preflight compares score, trace, state and configuration digest. The CL alias shares its active switches with FINAL3_K10. Its historical pin differs.\n')
    table('Pin/A/B/Trace prefix/Replay/Result',rows)

if __name__=='__main__':
    from .report import emit
    emit(check)
