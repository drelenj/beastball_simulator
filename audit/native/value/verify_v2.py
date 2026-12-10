"""Verify carrier V2 identities, telemetry neutrality and lane determinism."""
import argparse
import json
from pathlib import Path

from audit.native.soak.run import BOOK, preflight_reference
from .calibration import report, samples
from .verify import identity, read


def verify(root):
    baseline = read(root/'baseline', 'ga-s01')
    assert identity(baseline) == preflight_reference('FINAL3_K10',BOOK)
    print('Historical FINAL3_K10:', json.dumps(identity(baseline),sort_keys=True))
    references = {'FINAL3_K10_V2': identity(read(root/'v2', 'ga-s01'))}
    games = []
    for game in ('ga-s01','ga-s02'):
        one = read(root/'single',game)
        four = read(root/'multi',game)
        assert identity(one) == identity(four), f'lane or telemetry drift: {game}'
        assert 'outcome_moments' in one and 'outcome_moments' not in four
        assert one['outcome_moments']['pass_'] and one['outcome_moments']['contact']
        games.append(one)
        print('One vs four lanes with telemetry check:',game,json.dumps(identity(four),sort_keys=True))
    references['FINAL3_K10_V2SL'] = identity(games[0])
    (root/'identities.json').write_text(json.dumps(references,indent=2,sort_keys=True)+'\n')
    covered, excluded = samples(games)
    result = dict(exclusions=excluded, calibration=report(
        covered,lambda kind,row:row['forecast']['prediction']))
    (root/'probe.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    verify(parser.parse_args().root)


if __name__ == '__main__':
    main()
