"""Emit the complete seed-1 preflight record using the selected schedule layout."""
import argparse
import json
from pathlib import Path

from audit.native.soak.run import play, schedule
from native.nbl_roster import DEFAULT_BOOK


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--book',type=Path,default=DEFAULT_BOOK)
    parser.add_argument('--lanes',type=int,choices=(1,4),default=1)
    args = parser.parse_args()
    lanes = [schedule()[lane::args.lanes] for lane in range(args.lanes)]
    game, = [row for lane in lanes for row in lane if row['id']=='ga-s01']
    historical = args.book.resolve()!=DEFAULT_BOOK.resolve()
    arm = 'FINAL2' if historical else 'FINAL2_K10'
    result = play(arm,game['teams'],game['seed'],book=args.book)
    if result['status']!='final' or result['invariants']!='passed':
        raise ValueError('reference match failed')
    keep = ('score','trace_hash','state_hash','config_digest')
    args.output.write_text(json.dumps({k:result[k] for k in keep},sort_keys=True)+'\n')


if __name__=='__main__':
    main()
