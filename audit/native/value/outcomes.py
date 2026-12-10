"""Join admitted belief forecasts to committed outcomes outside the simulation."""
from collections import Counter

from .fit_outcomes import CONTACT_GAP_MS, team

CLOSE = {'boundary', 'restart_awarded', 'period_end', 'match_complete', 'goal', 'restart_release'}
OUTCOMES = dict(pass_=('caught_target', 'caught_teammate', 'intercepted', 'loose_own',
                       'loose_opponent', 'out_of_bounds'),
                handoff=('complete', 'loose_own', 'loose_opponent'),
                contact=('continues', 'tackled', 'fumble', 'strip'))


class OutcomeObserver:
    def __init__(self, port):
        self.engine = engine = port.m.e
        self.decisions = []
        self.ground = set()
        acquire = engine.acquire

        def observed_acquire(player, *args, **kwargs):
            loose = engine.s.ball.mode == port.types.BallMode.LOOSE
            start = len(engine.log)
            result = acquire(player, *args, **kwargs)
            if result and loose:
                self.ground.update(row['id'] for row in engine.log[start:] if row['event'] == 'control')
            return result

        engine.acquire = observed_acquire

    def decision(self, intent, forecast):
        self.decisions.append((self.engine.event_seq, intent.athlete, intent.kind, intent.target,
                               intent.intent_id, forecast))

    def finish(self):
        return join(self.engine.log, self.decisions, self.ground)


def join(events, decisions, ground):
    data = dict(pass_=[], handoff=[], contact=[])
    latest, transfers = {}, {}
    contact = flight = None
    holds = set()
    pending = iter(decisions)
    decision = next(pending, None)
    # The committed strip is logged after its forced loose release. The
    # wind-up note is a proposal and does not prove that the strip happened.
    strips = {(row['t_ms'], row['data']['target']) for row in events if row['event'] == 'strip'}

    def record(kind, state, outcome, row, **extra):
        data[kind].append(dict(state, outcome=outcome, terminal_event=row['event'],
                               end_ms=row['t_ms'], **extra))

    def witness(kind, row, actor, forecast, target=None):
        return dict(athlete=actor, target=target, event_id=row['id'], start_ms=row['t_ms'],
                    forecast=forecast[1].get(kind) if forecast else None,
                    decision_id=forecast[0] if forecast else None,
                    move=forecast[1]['move'] if forecast else None)

    for row in events:
        event, details = row['event'], row['data']
        while decision is not None and decision[0] < row['id']:
            _, actor, kind, target, action, forecast = decision
            latest[actor] = action, forecast
            if kind in ('pass', 'handoff'):
                transfers[actor, kind, target] = action, forecast
            decision = next(pending, None)

        # Pass and exchange windows end at committed control or stoppage.
        if flight:
            name, state, loose = flight
            if event == 'control':
                secured = details['player']
                same = team(secured) == team(state['athlete'])
                if loose or row['id'] in ground or name == 'handoff':
                    outcome = 'loose_own' if same else 'loose_opponent'
                else:
                    outcome = ('caught_target' if secured == state['target'] else 'caught_teammate') if same else 'intercepted'
                record(name, state, outcome, row, secured_by=secured)
                flight = None
            elif (event in CLOSE or event in ('release', 'handoff_fumble')):
                outcome = 'out_of_bounds' if event == 'boundary' and name == 'pass_' else None
                record(name, state, outcome, row)
                flight = None
            elif event == 'touch' or row['ball_mode'] == 'loose':
                flight = name, state, True
        if event == 'release' and details['kind'] == 'pass':
            actor, target = details['player'], details.get('target')
            forecast = transfers.pop((actor, 'pass', target), None)
            flight = 'pass_', witness('pass', row, actor, forecast, target), False
        elif event in ('handoff_complete', 'handoff_fumble'):
            actor, target = details['giver'], details['receiver']
            forecast = transfers.pop((actor, 'handoff', target), None)
            state = witness('handoff', row, actor, forecast, target)
            if event == 'handoff_complete':
                record('handoff', state, 'complete', row, secured_by=target)
            else:
                flight = 'handoff', state, True

        if contact and not holds and row['t_ms'] - contact[1] > CONTACT_GAP_MS:
            record('contact', contact[0], 'continues', row)
            contact = None
        carrier = details.get('target') if event in ('c3_hold_start', 'hit_stick_contact') else None
        if event == 'c3_collision':
            carrier = details.get('carrier')
            a, b = details['a'], details['b']
            if carrier not in (a, b) or team(a) == team(b):
                carrier = None
        if carrier is not None:
            if contact and contact[0]['athlete'] != carrier:
                record('contact', contact[0], 'continues', row)
                contact = None
                holds.clear()
            current = contact[0] if contact else witness('contact', row, carrier, latest.get(carrier))
            contact = current, row['t_ms']
            if event == 'c3_hold_start':
                holds.add(details['actor'])
        if not contact:
            continue
        state = contact[0]
        if event == 'c3_hold_end' and details['target'] == state['athlete']:
            holds.discard(details['actor'])
            contact = state, row['t_ms']
        if event == 'tackle_count' and details['target'] == state['athlete']:
            label = 'tackled'
        elif event == 'strip' and details['target'] == state['athlete']:
            label = 'strip'
        elif (event == 'release' and details.get('kind') == 'loose'
              and details.get('forced') and details.get('player') == state['athlete']):
            label = 'strip' if (row['t_ms'], state['athlete']) in strips else 'fumble'
        elif event in CLOSE or event in ('control', 'release', 'handoff_fumble'):
            label = 'continues'
        elif row['carrier'] is None and row['ball_mode'] == 'loose' and event != 'c3_hold_end':
            label = 'fumble'
        else:
            continue
        record('contact', state, label, row)
        contact = None
        holds.clear()
    if events:
        if flight:
            record(flight[0], flight[1], None, events[-1])
        if contact:
            record('contact', contact[0], 'continues', events[-1])
    return data
