"""Compare both lane layouts and reconstruct the pilot gate records."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean
import sys

from audit.native.lab46.run import schedule


def load(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def verify(single, sharded, destination):
    expected = {'-'.join(map(str,key))+'.json.gz' for key in schedule(True)}
    for directory in (single,sharded):
        assert {p.name for p in directory.glob('*.json.gz')} == expected, directory
        assert not list(directory.glob('*.failed')), directory

    totals = {arm:Counter() for arm in ('OLD','NEW')}
    durations = {arm:[] for arm in totals}
    timings = {arm:[] for arm in totals}
    groups = ('block_outcomes','fouls','illegal_contact_fouls','snap_violations')
    classifications = {arm:{key:Counter() for key in groups} for arm in totals}
    violations = []
    compared = 0
    destination.mkdir(parents=True,exist_ok=True)
    with (destination/'lane-comparison.txt').open('w') as output:
        print('drive trace_hash state_hash sha256_excluding_cpu_s',file=output)
        for name in sorted(expected):
            row, replica = load(single/name),load(sharded/name)
            arm = row['arm']
            timings[arm].append(row.pop('cpu_s'))
            replica.pop('cpu_s')
            assert row == replica, name
            digest = hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
            print(name.removesuffix('.json.gz'),row['trace_hash'],row['state_hash'],digest,file=output)
            if arm=='OLD':
                prior = Path(__file__).resolve().parent.parent/'rb343d'/'pilot'/name.replace('-OLD-','-',1)
                if prior.is_file():
                    original = load(prior)
                    assert all(original[k]==row[k] for k in ('trace_hash','state_hash','config_digest')), name
                    compared += 1
            contact = row['contact']
            totals[arm].update({
                'drives':1, 'broken_tackles':len(contact['broken_tackles']),
                'archer_arrows':sum(q['arrows'] for q in row['archer'].values()),
                **{key:contact[key] for key in ('blocks_engaged','offball_contacts','hit_sticks',
                                                'contact_decisions','tackle_engagements_ended',
                                                'strips_with_brace','strips_without_brace')},
            })
            durations[arm].extend(contact['block_durations_ms'])
            for field in groups[:-1]:
                classifications[arm][field].update(contact[field])
            classifications[arm]['snap_violations'].update(e['rule'] for e in row['snap_violations'])
            if contact['illegal_contact_fouls']:
                violations.append(dict(drive=name,fouls=[e for e in contact['events']['foul']
                                                         if e['data']['reason'] in contact['illegal_contact_fouls']]))
    summaries = {
        arm:dict(totals[arm],**classifications[arm],cpu_s_mean=mean(timings[arm]),
                 block_closes=len(durations[arm]),
                 block_duration_ms_mean=mean(durations[arm]) if durations[arm] else None)
        for arm in totals
    }
    (destination/'pilot-counts.json').write_text(json.dumps(summaries,sort_keys=True,indent=2)+'\n')
    (destination/'illegal-contact-witnesses.json').write_text(json.dumps(violations,sort_keys=True,indent=2)+'\n')
    print(f'{len(expected)} lane comparisons, {compared} OLD identities against the archived RB-3.43d pilot')
    print(json.dumps(summaries,sort_keys=True,indent=2))
    return bool(violations)


if __name__=='__main__':
    raise SystemExit(verify(*map(Path,sys.argv[1:4])))
