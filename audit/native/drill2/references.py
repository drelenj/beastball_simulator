"""Install the fitted bytes and record the actual reference matches before collection."""
from hashlib import sha256
from pathlib import Path
from native.nbl_roster import HISTORICAL_BOOK
from time import process_time

from audit.native.soak.run import DRILL_ARMS, DRILL_DIR, DRILL_MODEL, play
from native.oracle.drill2.mine import write_json


def main():
    data = (DRILL_DIR/'drill-v2.json').read_bytes()
    DRILL_MODEL.write_bytes(data)
    (DRILL_DIR/'artifact.sha256').write_text(sha256(data).hexdigest()+'\n')
    rows = {}
    for arm in DRILL_ARMS:
        start = process_time()
        result = play(arm, ['Garvian Guardians','Ala Apex'], 1, book=HISTORICAL_BOOK)
        if result['status']!='final' or result['invariants']!='passed':
            raise ValueError(result['status'])
        rows[arm] = {k:result[k] for k in ('score','trace_hash','state_hash','config_digest')}
        rows[arm]['cpu_s'] = process_time()-start
    write_json(DRILL_DIR/'identities.json',rows)


if __name__=='__main__':
    main()
