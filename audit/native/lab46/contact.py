"""Observer of contact adjudication. Owns neither movement nor decisions."""
from collections import Counter
from bisect import bisect_left

# These offences concern physical contact. Zone residence, arrows, clock and
# restart offences are retained independently in the foul ledger.
ILLEGAL_CONTACT = frozenset({
    'after_whistle', 'archer_contact', 'blindside', 'contact_speed', 'dangerous_surface',
    'exit_obstruction', 'freeze_recovery', 'frozen_contact', 'grounded_contact',
    'head', 'head_contact', 'hold', 'illegal_contact', 'immune_contact', 'ineligible_contact',
    'neck', 'neck_contact', 'noncarrier_wrap', 'protected_keeper', 'protected_recovery',
    'recovery_interference', 'zone_intervention',
})
BLOCK_OUTCOMES = ('stalemate','drive_back','overpowered','shed')


class ContactObserver:
    def __init__(self):
        self.strip_brace = {}

    def attach(self, engine):
        strip = engine.strip

        def observe_strip(actor, target, *args, **kwargs):
            intent = getattr(engine.s.players[target], 'native_intent', None)
            braced = getattr(intent, 'contact', None) == 'brace'
            mark = len(engine.log)
            result = strip(actor,target,*args,**kwargs)
            for row in engine.log[mark:]:
                if row['event']=='strip':
                    self.strip_brace[row['id']] = braced
            return result

        engine.strip = observe_strip

    def summary(self, rows):
        events = {kind:[] for kind in ('block_engaged','block_shed','offball_contact',
                                      'hit_stick_contact','foul','contact_decision','strip')}
        grounded = {}
        holds = []
        for row in rows:
            kind, data = row['event'], row['data']
            if kind in events:
                events[kind].append(row)
            if kind=='tackle_count':
                grounded.setdefault(data.get('carrier') or data['target'],[]).append(row['t_ms'])
            elif kind=='c3_hold_end':
                holds.append(row)

        # An official tackle closes any live engagement on that carrier.
        # Match the kernel's fractional timestamps to the adjudication clock
        # (the next integer millisecond), including multi-tackler groundings.
        broken = []
        for hold in holds:
            data = hold['data']
            times = grounded.get(data['target'],())
            at = bisect_left(times,data['start_ms']-.001)
            if at==len(times) or times[at]>data['end_ms']+1.001:
                broken.append(hold)

        # Old block_shed is the close event, with no pushing-contest outcome.
        # NEW can also record a terminal shed during the first physics step.
        outcomes = Counter(r['data'].get('outcome','unclassified') for r in events['block_shed'])
        fouls = Counter(r['data']['reason'] for r in events['foul'])
        illegal = Counter({key:n for key,n in fouls.items() if key in ILLEGAL_CONTACT})
        strips = [dict(row,braced=self.strip_brace[row['id']]) for row in events.pop('strip')]
        return dict(contact=dict(
            events=events, blocks_engaged=len(events['block_engaged']),
            block_durations_ms=[r['data']['duration_ms'] for r in events['block_shed']],
            block_outcomes=dict(outcomes), offball_contacts=len(events['offball_contact']),
            hit_sticks=len(events['hit_stick_contact']), fouls=dict(fouls),
            illegal_contact_fouls=dict(illegal), contact_decisions=len(events['contact_decision']),
            tackle_engagements_ended=len(holds), broken_tackles=broken, strips=strips,
            strips_with_brace=sum(r['braced'] for r in strips),
            strips_without_brace=sum(not r['braced'] for r in strips),
        ))
