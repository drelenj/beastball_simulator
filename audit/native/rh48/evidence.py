"""Raw read-handoff events and reproducible two-game replay checks."""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path

from native.read_handoff import PASSING_SHARE


def collect(events):
    screens = {row['data']['intent_id'] for row in events
               if row['event'] == 'read_handoff_support' and row['data']['screen']
               and row['data']['selected'] == row['data']['issued_kind'] == 'block'}
    names = {'handoff_start', 'handoff_complete', 'handoff_fumble',
             'read_handoff_decision', 'read_handoff_support', 'read_handoff_mesh'}
    return [dict(event=row['event'], live_ms=row['live_ms'], t_ms=row['t_ms'], **row['data'])
            for row in events if row['event'] in names or (
                row['event'] in ('foul', 'block_engaged') and row['data'].get('intent_id') in screens)]


def read(directory, game):
    row = json.loads(gzip.decompress((directory/'games'/f'{game}.json.gz').read_bytes()))
    if row['status'] != 'final' or row['invariants'] != 'passed':
        raise ValueError(f'{game}: incomplete game')
    return row


def identity(game):
    return {key: game[key] for key in ('score', 'trace_hash', 'state_hash', 'config_digest', 'workbook_sha256')}


def tally(rows, *, minimum_speed_share=.50):
    outcomes = {r['command_id']: r['event'] for r in rows
                if r['event'] in ('handoff_complete', 'handoff_fumble')}
    counts = Counter()
    for row in rows:
        event = row['event']
        if event == 'handoff_start':
            counts['handoff_starts'] += 1
            stride = (row['receiver_speed_share'] >= minimum_speed_share
                      and row['receiver_forward_mps'] > 0
                      and row['relative_past_mps'] >= PASSING_SHARE*row['receiver_top_speed'])
            counts['starts_in_stride'] += int(stride)
            counts['scripted_starts'] += int(row['scripted'])
            outcome = outcomes.get(row['command_id'], 'not_completed')
            counts[outcome] += 1
            if outcome == 'handoff_complete':
                counts['complete_in_stride'] += int(stride)
        elif event == 'read_handoff_decision':
            counts['choice_'+row['choice']] += 1
        elif event == 'read_handoff_mesh':
            counts['mesh_offered'] += len(row['offered'])
            counts['mesh_chosen'] += int(row['chosen'] is not None)
        elif event == 'read_handoff_support':
            counts['run_by'] += int(row['selected'] == 'run_by')
            if row['screen']:
                counts['screen_offered'] += 1
                if row['selected'] == 'block':
                    counts['screen_selected'] += 1
                    counts['screen_admitted'] += int(row['issued_kind'] == 'block'
                                                     and row['admission'] == 'accepted')
        elif event == 'block_engaged':
            counts['screen_engaged'] += 1
        elif event == 'foul':
            counts['screen_fouls'] += 1
    return dict(sorted(counts.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('one', type=Path)
    parser.add_argument('four', type=Path)
    args = parser.parse_args()
    result = {}
    pooled = []
    pooled_gives = []
    pooled_calls = []
    pooled_forecasts = []
    pooled_read_samples = []
    pooled_release_records = []
    has_mesh_records = False
    has_run_records = False
    for game in ('ga-s01', 'ga-s02'):
        one, four = read(args.one, game), read(args.four, game)
        assert identity(one) == identity(four), game
        assert one['read_handoff'] == four['read_handoff'], game
        runs = one.get('run_by_runs')
        assert runs == four.get('run_by_runs'), game
        counts = tally(one['read_handoff'],minimum_speed_share=.50 if runs is None else 0.)
        result[game] = dict(identity=identity(one), counts=counts)
        if runs is not None:
            has_run_records = True
            pooled.extend(runs)
            counts.update(run_by_runs=len(runs), eligible_runs=sum(row['eligible'] for row in runs))
            result[game]['run_by_distribution'] = distribution(runs)
            if any('carrier_decisions' in row for row in runs):
                clock = shot_clock_turnovers(one)
                assert clock == shot_clock_turnovers(four), game
                counts.update(mesh_runs=sum(row['mesh_chosen'] for row in runs),
                              shot_clock_turnovers=sum(clock.values()))
                result[game].update(
                    ends_by_reason=Counter(row['end_reason'] for row in runs),
                    eligibility_failures=Counter(decision['first_failure'] for row in runs
                                                 for decision in row['carrier_decisions']),
                    shot_clock_turnovers_by_team=clock,
                )
        if 'mesh_runs' in one:
            has_mesh_records = True
            for field in ('mesh_runs', 'read_gives', 'box_score'):
                assert one[field] == four[field], (game, field)
            assert len(one['mesh_runs']) == counts.get('mesh_chosen', 0), game
            verify_exchanges(one)
            pooled_gives.extend(one['read_gives'])
            result[game].update(mesh_summary=mesh_summary(one['mesh_runs']),
                                exchange_summary=exchange_summary(one['read_gives']))
        if 'run_call_events' in one:
            assert one['run_call_events'] == four['run_call_events'], game
            pooled_calls.extend(one['run_call_events'])
            result[game].update(run_calls=call_summary(one['run_call_events']),
                                coordination=coordination_summary(one))
        if 'called_forecasts' in one:
            records = one['called_forecasts']
            assert records == four['called_forecasts'], game
            assert sum(row['mesh_offered'] for row in records) == counts.get('mesh_offered',0), game
            assert sum(row['mesh_chosen'] for row in records) == counts.get('mesh_chosen',0), game
            pooled_forecasts.extend(records)
            result[game]['called_forecasts'] = forecast_summary(records)
        if 'run_ball_status' in one:
            assert one['run_ball_status'] == four['run_ball_status'], game
            releases = one['run_ball_status']
            reads = mesh_read_samples(one['mesh_runs'])
            result[game].update(run_ball_status=release_summary(releases), mesh_read_samples=reads)
            pooled_read_samples.extend(reads)
            pooled_release_records.extend(releases)
    if has_run_records:
        result['pooled_run_by_distribution'] = distribution(pooled)
    if has_mesh_records:
        result['pooled_exchange_summary'] = exchange_summary(pooled_gives)
    if pooled_calls:
        result['pooled_run_calls'] = call_summary(pooled_calls)
    if pooled_forecasts:
        result['pooled_called_forecasts'] = forecast_summary(pooled_forecasts)
    if pooled_read_samples:
        result['pooled_mesh_read_accuracy'] = read_accuracy(pooled_read_samples)
    if pooled_release_records:
        result['pooled_run_ball_status'] = release_summary(pooled_release_records)
    print(json.dumps(result, indent=2, sort_keys=True))


def shot_clock_turnovers(game):
    counts = {'A': 0, 'B': 0}
    for possession in game['box_score']['possessions']:
        if possession['end_reason'] == 'possession_expiry':
            counts[possession['team']] += 1
    return counts


def mesh_summary(records):
    realized = [row for row in records if row['actual_read_ms'] is not None]
    return dict(choices=len(records), reads=len(realized),
                outcomes=Counter(row['outcome'] for row in records),
                ends_by_reason=Counter(row['end_reason'] for row in records),
                read_minus_scheduled_ms=percentiles(
                    [row['actual_read_ms']-row['scheduled_read_ms'] for row in realized]))


def verify_exchanges(game):
    events = {(row['event'], row['command_id']): row for row in game['read_handoff']
              if row['event'] in ('handoff_start', 'handoff_complete')}
    for exchange in game['read_gives']:
        command = exchange['command_id']
        for stage in ('start', 'complete'):
            event = events.get(('handoff_' + stage, command))
            sample = exchange.get(stage)
            assert (sample is None) == (event is None), (command, stage)
            if sample is not None:
                assert sample['t_ms'] == event['t_ms'], (command, stage)
    for mesh in game['mesh_runs']:
        actual = mesh['actual_read_ms']
        if actual is not None:
            assert mesh['scheduled_read_ms'] <= actual <= mesh['forecast_meet_ms'], mesh


def call_summary(events):
    sent = Counter()
    delivered = Counter()
    latency = []
    for event in events:
        if event['event'] == 'sent':
            sent[event['kind']] += 1
        else:
            delivered[event['kind']] += 1
            assert event['t_ms'] == event['due_ms'] == event['sent_ms'] + event['latency_ms']
            latency.append(event['latency_ms'])
    return dict(sent=sent, delivered=delivered, latency_ms=percentiles(latency))


def forecast_summary(records):
    assert all(not row['mesh_offered'] or row['first_failure'] == 'none' for row in records)
    return dict(
        decisions=len(records),
        distinct_runs=len({row['call_id'] for row in records}),
        failures=Counter(row['first_failure'] for row in records),
        **{key: percentiles([row[key] for row in records if row[key] is not None])
           for key in ('speed_share', 'relative_mps', 'gap_m')},
    )


def mesh_read_samples(meshes):
    rows = []
    for mesh in meshes:
        assert mesh['scheduled_read_ms'] <= mesh['forecast_meet_ms'], mesh
        if mesh['read_decision_ms'] is None:
            continue
        sample = mesh['at_read']
        assert sample['t_ms'] == mesh['read_decision_ms'], mesh
        rows.append(dict(carrier=mesh['carrier'], runner=mesh['runner'], call_id=mesh['call_id'],
                         outcome=mesh['outcome'], eligible=mesh['actual_read_ms'] is not None,
                         scheduled_ms=mesh['scheduled_read_ms'], forecast=mesh['forecast_at_read'],
                         **sample))
    return rows


def read_accuracy(rows):
    result = {}
    for witness in ('forecast','believed','true'):
        result[witness] = {}
        for metric in ('speed_share','relative_mps','gap_m'):
            values = [row[witness][metric] for row in rows
                      if row[witness] is not None and row[witness][metric] is not None]
            result[witness][metric] = dict(n=len(values), p10_p50_p90=percentiles(values))
    return result


def release_summary(rows):
    counts = Counter()
    for row in rows:
        if row['true_ball_mode'] in ('passed','shot','loose'):
            evidence = 'genuine_flight_or_loose'
        elif row['true_holder'] == row['carrier']:
            signal = row['signal']
            captured = signal['captured_ms'] if signal else None
            due = signal['delivery_due_ms'] if signal else None
            secured = row['true_control_ms']
            if None in (captured, due, secured):
                evidence = 'held_timing_unknown'
            elif secured + due - captured > row['t_ms']:
                evidence = 'catch_within_latency'
            elif secured > captured:
                evidence = 'catch_after_frame'
            else:
                evidence = 'already_held_at_frame'
        else:
            evidence = 'other_ball_state'
        counts[f"{row['source']}/{row['outcome']}/{evidence}"] += 1
    return dict(records=len(rows), categories=counts)


def coordination_summary(game):
    starts = Counter(row['kind'] for row in game['read_handoff'] if row['event'] == 'handoff_start')
    completes = Counter(row['kind'] for row in game['read_handoff'] if row['event'] == 'handoff_complete')
    reads = Counter(row['choice'] for row in game['read_handoff']
                    if row['event'] == 'read_handoff_decision' and row['path'] == 'immediate')
    meshes = game['mesh_runs']
    split = {path: mesh_summary([row for row in meshes if row['path'] == path])
             for path in ('called', 'immediate')}
    answers = {(row['run_id'], row['sent_ms']): row for row in game['run_call_events']
               if row['event'] == 'delivered' and row['kind'] == 'answer'}
    answered = sum((row['call_id'], row['chosen_ms']) in answers and
                   answers[row['call_id'], row['chosen_ms']]['t_ms'] < row['scheduled_read_ms']
                   for row in meshes)
    events = {row['command_id']: row['kind'] for row in game['read_handoff']
              if row['event'] == 'handoff_start'}
    assert all(events[row['command_id']] == row['kind'] for row in game['read_handoff']
               if row['event'] == 'handoff_complete')
    for kind in ('planned', 'coordinated', 'opportunity'):
        ledger = sum(row[f'handoffs_{kind}'] for row in game['box_score']['teams'])
        assert ledger == completes[kind], kind
    return dict(starts_by_kind=starts, completions_by_kind=completes, mesh_paths=split,
                answers_before_read=answered, scheduled_meshes=sum(
                    row['end_reason'] != 'not_admitted' for row in meshes),
                immediate_read_outcomes=reads)


def exchange_summary(gives):
    result = dict(gives=len(gives), outcomes=Counter(g['end_reason'] for g in gives))
    completed = [g for g in gives if 'complete' in g]
    result['completed_with_movement_change'] = sum(bool(g['movement_changes']) for g in completed)
    result['movement_changes_to_kind'] = Counter(change['command']['kind'] for g in completed
                                                 for change in g['movement_changes'])
    for stage in ('read', 'start', 'complete'):
        samples = [g[stage] for g in gives if stage in g]
        true = [row['true'] for row in samples]
        result[stage] = dict(
            n=len(samples),
            in_stride=sum(s['forward_mps'] > 0 and s['relative_mps'] >= PASSING_SHARE * s['top_speed']
                          for s in true),
        )
        for witness in ('believed', 'true'):
            values = [row[witness] for row in samples if row[witness] is not None]
            result[stage][witness] = dict(
                n=len(values),
                **{k: percentiles([sample[k] for sample in values])
                   for k in ('speed_share', 'relative_mps')},
            )
    for witness in ('believed', 'true'):
        for stage in ('read', 'start'):
            values = [g[stage][witness] for g in completed if g[stage][witness] is not None]
            result[stage][witness + '_completions'] = dict(
                n=len(values),
                **{k: percentiles([sample[k] for sample in values])
                   for k in ('speed_share', 'relative_mps')},
            )
    return result


def percentiles(values):
    if not values:
        return None
    points = sorted(values)
    out = []
    for fraction in (.10,.50,.90):
        index = fraction*(len(points)-1)
        lower = int(index)
        upper = min(lower+1,len(points)-1)
        out.append(points[lower]+(index-lower)*(points[upper]-points[lower]))
    return out


def distribution(runs):
    return {key:percentiles([row['closest'][key] for row in runs])
            for key in ('speed_share','relative_mps','distance_m')}


if __name__ == '__main__':
    main()
