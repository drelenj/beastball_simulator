"""Expected possession points from PRISM beliefs and public league samples."""
from math import hypot, sqrt

from . import cognition_rb3 as rb, paired_policy as paired
from .ladder import catch_capacity, catch_exponent, pass_target
from .throw_speed import release_speed
from .turnovers import projected

GATHER_S = .35
FRESH_POSSESSION_MS = 30_000
PASS_MISS = .4  # The Native receiver-safe release model's design miss.
PRESSURE_M = 3.
BALL_RADIUS_M = .1075
AIM_ROUNDING_M = .001  # Existing carrier intents round both coordinates to millimetres.


def unit_interval(value):
    return max(0., min(1., value))


class CarrierValues:
    def __init__(self, table, view, tracks):
        self.table = table
        self.view = view
        self.opponents = paired.opponents(view, tracks)
        self.known = {track.entity: track for track in tracks}
        self.start = view.x, view.y
        self.goal = 100. - view.own_goal_x
        self.count = view.signals.tackle_count
        self.clock = view.signals.possession_ms
        reaction = dict(view.individual_ratings).get('reaction', .70)
        self.horizon = view.core_decision_ms * (1 + .4 * (.70 - reaction)) / 1000
        self.transfer_cache = {}
        self.carry_cache = {}
        self.shot_value = None

    def nearest(self, spot, seconds):
        return min((hypot(x - spot[0], y - spot[1])
                    for x, y in (projected(other, self.view, seconds) for other in self.opponents)),
                   default=None)

    def at(self, spot, seconds=0., *, next_tackle=False, pressure=None):
        x, y = spot
        if pressure is None:
            pressure = self.nearest(spot, seconds)
        return self.table.value(hypot(self.goal - x, y - 50.), abs(y - 50.),
                                self.count + next_tackle, self.clock - 1000 * seconds, pressure)

    def retain(self):
        return self.at(self.start, self.horizon)

    def run(self, aim):
        """Bound the chosen route by the next deliberate decision."""
        dx, dy = aim[0] - self.start[0], aim[1] - self.start[1]
        length = hypot(dx, dy)
        body = self.view.body
        if length < AIM_ROUNDING_M or body is None:
            return self.start, self.horizon, lambda t: self.start
        ux, uy = dx / length, dy / length
        speed = body.vx * ux + body.vy * uy
        brake = max(.1, body.braking)
        wait = max(0., -speed / brake)
        speed = min(body.maximum_speed, max(0., speed))
        acceleration = max(.1, body.acceleration)
        ramp = (body.maximum_speed - speed) / acceleration
        ramp_distance = (speed + body.maximum_speed) * ramp / 2

        def position(seconds):
            active = max(0., seconds - wait)
            accelerating = min(ramp, active)
            distance = speed * accelerating + acceleration * accelerating ** 2 / 2
            distance += body.maximum_speed * max(0., active - ramp)
            distance = min(length, distance)
            return self.start[0] + ux * distance, self.start[1] + uy * distance

        if length <= ramp_distance:
            time = 2 * length / (speed + sqrt(speed * speed + 2 * acceleration * length))
        else:
            time = ramp + (length - ramp_distance) / max(.1, body.maximum_speed)
        time = min(self.horizon, time + wait)
        return position(time), time, position

    def encounter(self, time, position):
        if not self.opponents:
            return float(bool(self.view.own_held)), self.start, 0., None
        reaches = {other.entity: (other, rb.opp_reach(self.view, other)) for other in self.opponents}
        best = (0., self.start, 0., None)
        first = None
        for i in range(5):
            elapsed = time * i / 4
            spot = position(elapsed)
            trials = (reaches[first[2].entity],) if first else reaches.values()
            arrival, _, defender = min((rb.typical_time_to(other, *spot, reach, self.view),
                                        other.entity, other) for other, reach in trials)
            probability = unit_interval(.5 + (elapsed - arrival) / self.horizon)
            if self.view.own_held and i == 0:
                return 1., spot, elapsed, defender
            if first is None and arrival <= elapsed:
                first = spot, elapsed, defender
            if probability > best[0]:
                best = probability, spot, elapsed, defender
            if probability == 1.:
                break
        return (best[0], *first) if first else best

    def carry(self, aim, contact=None, *, boundary=False):
        if aim is None:
            return self.retain()
        key = (aim, contact, boundary)
        if key not in self.carry_cache:
            self.carry_cache[key] = self._carry(aim, contact, boundary)
        return self.carry_cache[key]

    def _carry(self, aim, contact, boundary):
        from .contact_layer import carrier_survival

        end, time, position = self.run(aim)
        continues = -self.opponent_value(end, time) if boundary else self.at(end, time)
        probability, spot, elapsed, opponent = self.encounter(time, position)
        if not probability:
            return continues
        if self.table.models is not None:
            return (1. - probability)*continues + probability*self.contact_points(
                contact, probability, spot, elapsed, opponent)
        survival = carrier_survival(self.view, opponent, contact, self.table.tackle_rate, self.opponents)
        after_contact = self.at(spot, elapsed, pressure=0.)
        tackled = self.at(spot, elapsed, next_tackle=True, pressure=0.)
        return (1. - probability) * continues + probability * (
            survival * after_contact + (1. - survival) * tackled)

    def shoot(self, plan):
        if self.shot_value is None:
            self.shot_value = paired.shot_points(self.view, plan, scoring_table=True)
        return self.shot_value

    def stretch(self, aim):
        if not paired.stretch_available(self.view, self.opponents):
            return self.carry(aim)
        end, time, position = self.run(aim)
        contact, spot, elapsed, opponent = self.encounter(time, position)
        from .contact_layer import carrier_survival

        survival = carrier_survival(self.view, opponent, None, self.table.tackle_rate)
        reward = self.view.ladder_data[1]
        if self.table.models is not None:
            return (1. - contact)*reward + contact*self.contact_points(None, contact, spot, elapsed, opponent)
        return (1. - contact) * reward + contact * (
            survival * self.at(spot, elapsed, pressure=0.)
            + (1. - survival) * self.at(spot, elapsed, next_tackle=True, pressure=0.))

    def option(self, intent, *, boundary=False):
        if intent.kind == 'carry':
            if boundary:
                from .turnovers import boundary_risk

                boundary = boundary_risk(self.view, self.run(intent.aim)[0])
            return self.carry(intent.aim, intent.contact, boundary=boundary)
        if intent.kind == 'retain':
            return self.retain()
        if intent.kind == 'shoot':
            return self.shoot(rb.shot_plan(self.view, self.known.values()) if self.shot_value is None else None)
        if intent.kind == 'stretch':
            return self.stretch(intent.aim)
        if intent.kind in ('pass', 'handoff'):
            return self.transfer(intent.target, intent.aim, handoff=intent.kind == 'handoff',
                                 speed=intent.speed if intent.technique in ('jet_toss', 'quick_led') else None,
                                 height=intent.height, wait_ms=intent.wait_ms,
                                 jet_toss=intent.technique == 'jet_toss')
        raise ValueError(f'no expected-points model for carrier option {intent.kind!r}')

    def security(self, receiver, speed, miss):
        settings = self.view.ladder_data
        teammates, mass = settings[4:] if len(settings) > 4 else ((), .43)
        catching = dict(teammates).get(receiver, .7)
        flags = self.view.paired_fixes
        capacity = catch_capacity(catching, miss, mass, flags)
        return 1. / (1. + (.5 * mass * speed ** 2 / capacity) ** catch_exponent(flags)) if capacity else 0.

    def speed(self, receiver, distance):
        view = self.view
        return (pass_target(view, receiver, distance) if paired.enabled(view, 'pass_speed')
                else release_speed(distance, view.max_throw_speed))

    def opponent_value(self, spot, seconds):
        ix, iy = spot
        pressure = min((hypot(x - ix, y - iy) for x, y in
                        (projected(mate, self.view, seconds) for mate in self.known.values()
                         if mate.team == self.view.team and mate.role != 'archer')),
                       default=hypot(self.view.x - ix, self.view.y - iy))
        pressure = min(pressure, hypot(self.view.x - ix, self.view.y - iy))
        return self.table.value(hypot(self.view.own_goal_x - ix, iy - 50.), abs(iy - 50.),
                                0, FRESH_POSSESSION_MS, pressure)

    def loose(self, spot, seconds):
        p = self.table.recovery(hypot(self.goal - spot[0], spot[1] - 50.))
        return p * self.at(spot, seconds) - (1. - p) * self.opponent_value(spot, seconds)

    def transfer(self, receiver, aim, *, handoff=False, speed=None, height=1.6, wait_ms=0, jet_toss=False):
        key = receiver, aim, handoff, speed, height, wait_ms, jet_toss
        if key not in self.transfer_cache:
            self.transfer_cache[key] = self._transfer(*key)
        return self.transfer_cache[key]

    def exchange_time(self):
        from .rulebook.handoff_block import handoff_delay_ms

        return handoff_delay_ms(dict(self.view.own_skills).get('ball_handling', .7)) / 1000

    def _transfer(self, receiver, aim, handoff, speed, height, wait_ms, jet_toss):
        if self.table.models is not None:
            forecast = self.delivery_description(receiver, aim, handoff, speed, height, wait_ms, jet_toss)
            if forecast is None:
                return 0.
            _, odds, points = forecast
            if handoff:
                exchange, gathered, delay = points
                return (odds['complete']*self.at(gathered,delay+GATHER_S)
                        + odds['loose_own']*self.at(exchange,delay)
                        - odds['loose_opponent']*self.opponent_value(exchange,delay))
            caught, interception, flight, release = points
            arrival = release+flight
            catch_time = arrival+GATHER_S
            other = min((projected(t,self.view,catch_time) for t in self.known.values()
                         if t.team == self.view.team and t.role != 'archer'
                         and t.entity not in (receiver,self.view.athlete)),
                        key=lambda p: hypot(p[0]-aim[0],p[1]-aim[1]), default=caught)
            distance = hypot(aim[0]-self.view.x,aim[1]-self.view.y)
            intercept_time = release+flight*hypot(interception[0]-self.view.x,interception[1]-self.view.y)/distance
            boundary, fraction = self.boundary_spot(aim)
            return (odds['caught_target']*self.at(caught,catch_time)
                    + odds['caught_teammate']*self.at(other,catch_time)
                    - odds['intercepted']*self.opponent_value(interception,intercept_time)
                    + odds['loose_own']*self.at(aim,arrival)
                    - odds['loose_opponent']*self.opponent_value(aim,arrival)
                    - odds['out_of_bounds']*self.opponent_value(boundary,release+flight*fraction))
        view = self.view
        track = self.known.get(receiver)
        if track is None or (aim is None and not handoff):
            return 0.
        if handoff:
            exchange_time = self.exchange_time()
            elapsed = exchange_time + GATHER_S
            exchange = projected(track, view, exchange_time)
            spot = projected(track, view, elapsed)
            body = view.body
            reach = body.reach + dict(view.body_reach).get(receiver, body.reach)
            gap = hypot(exchange[0]-self.start[0]-body.vx*exchange_time,
                        exchange[1]-self.start[1]-body.vy*exchange_time)
            # Use the same ball-radius tolerance as the physical exchange.
            miss = unit_interval((gap - reach) / BALL_RADIUS_M)
            hands = hypot(track.vx - body.vx, track.vy - body.vy)
            pressure = self.nearest(spot, elapsed)
            gather = 1. if pressure is None else unit_interval(pressure / PRESSURE_M)
            complete = gather * self.security(receiver, hands, miss)
            return complete * self.at(spot, elapsed, pressure=pressure) + (1. - complete) * self.loose(exchange, exchange_time)
        distance = hypot(aim[0] - self.start[0], aim[1] - self.start[1])
        speed = self.speed(receiver, distance) if speed is None else speed
        windup = self.exchange_time() if jet_toss else rb.release_time_s(view)
        margin, flight, interception = paired.arrival_clearance(
            view, aim, speed, height, self.opponents, wait_ms, details=True, windup_s=windup)
        if flight is None:
            return 0.
        wing = rb.LANE_MARGIN_M
        intercepted = unit_interval((wing - margin) / (2. * wing))
        complete = (1. - intercepted) * self.security(receiver, speed, PASS_MISS)
        loose = 1. - intercepted - complete
        release = windup + wait_ms / 1000
        elapsed = release + flight + GATHER_S
        caught = projected(track, view, elapsed)
        intercept_time = release + flight * hypot(interception[0] - view.x, interception[1] - view.y) / distance
        return (complete * self.at(caught, elapsed)
                + loose * self.loose(aim, release + flight)
                - intercepted * self.opponent_value(interception, intercept_time))

    def boundary_spot(self, aim):
        """First field edge along the offered release ray."""
        direction = tuple(b-a for a,b in zip(self.start,aim))
        fractions = [((100. if delta > 0 else 0.) - start)/delta
                     for start,delta in zip(self.start,direction) if abs(delta) > 1e-9]
        frac = max(0.,min(fractions,default=1.))
        return tuple(max(0.,min(100.,start+frac*delta))
                     for start,delta in zip(self.start,direction)), frac

    def transfer_features(self, intent):
        return self.delivery_description(
            intent.target, intent.aim, intent.kind == 'handoff',
            intent.speed if intent.technique in ('jet_toss','quick_led') else None,
            intent.height, intent.wait_ms, intent.technique == 'jet_toss')

    def delivery_description(self, target, aim, handoff, speed, height, wait_ms, jet):
        """A recorded or deployable forecast uses only the offered action and beliefs."""
        receiver = self.known.get(target)
        if receiver is None:
            return None
        view = self.view
        skills = dict(view.own_skills)
        ratings = dict(view.individual_ratings)
        teammates = dict(view.ladder_data[4]) if len(view.ladder_data) > 4 else {}
        features = dict(passer_catching=skills.get('catching', .7),
                        passer_throwing=skills.get('passing', .7),
                        passer_touch=ratings.get('touch', .7),
                        receiver_catching=teammates.get(target, .7),
                        receiver_throwing=.7)  # No teammate throwing rating is conveyed by the view.
        if handoff:
            if view.body is None:
                return None
            delay = self.exchange_time()
            exchange, gathered = (projected(receiver, view, t) for t in (delay, delay + GATHER_S))
            gap = hypot(exchange[0] - view.x - view.body.vx * delay,
                        exchange[1] - view.y - view.body.vy * delay)
            reach = view.body.reach + dict(view.body_reach).get(target, view.body.reach)
            hands = hypot(receiver.vx - view.body.vx, receiver.vy - view.body.vy)
            pressure = self.nearest(gathered, delay + GATHER_S)
            features.update(gap_m=gap, excess_gap_m=gap-reach, hand_speed=hands,
                            pressure=20. if pressure is None else min(20., pressure))
            if self.table.models is not None:
                return features, self.table.models.predict('handoff',features), (exchange,gathered,delay)
            gather = 1. if pressure is None else unit_interval(pressure / PRESSURE_M)
            complete = gather * self.security(target, hands, unit_interval((gap-reach)/BALL_RADIUS_M))
            recovery = self.table.recovery(hypot(self.goal - exchange[0], exchange[1] - 50.))
            old = {'complete': complete, 'loose_own': (1-complete)*recovery,
                   'loose_opponent': (1-complete)*(1-recovery)}
            return features, old, (exchange, gathered, delay)
        if aim is None:
            return None
        d = hypot(aim[0] - view.x, aim[1] - view.y)
        speed = self.speed(target,d) if speed is None else speed
        release = self.exchange_time() if jet else rb.release_time_s(view)
        margin, flight, interception = paired.arrival_clearance(
            view, aim, speed, height, self.opponents, wait_ms, details=True, windup_s=release)
        if flight is None:
            return None
        release += wait_ms / 1000
        caught = projected(receiver, view, release + flight + GATHER_S)
        pressure = self.nearest(caught, release + flight + GATHER_S)
        features.update(lane_margin=margin, distance_m=d, flight_s=flight, height_m=height,
                        release_height_m=paired.pass_release_height(view.body.height if view.body else None),
                        pressure=20. if pressure is None else min(20., pressure), release_speed=speed)
        if self.table.models is not None:
            return features, self.table.models.predict('pass',features), (caught,interception,flight,release)
        wing = rb.LANE_MARGIN_M
        intercepted = unit_interval((wing-margin)/(2*wing))
        complete = (1-intercepted) * self.security(target, speed, PASS_MISS)
        loose = 1-intercepted-complete
        recovery = self.table.recovery(hypot(self.goal - aim[0], aim[1] - 50.))
        old = dict(caught_target=complete, caught_teammate=0., intercepted=intercepted,
                   loose_own=loose*recovery, loose_opponent=loose*(1-recovery), out_of_bounds=0.)
        return features, old, (caught, interception, flight, release)

    def contact_features(self, aim, mode):
        _, time, position = self.run(aim or self.start)
        probability, spot, elapsed, rival = self.encounter(time, position)
        return self.contact_description(mode, probability, spot, elapsed, rival)

    def contact_description(self, mode, probability, spot, elapsed, rival):
        from .contact_layer import carrier_survival

        body = self.view.body
        skills = dict(self.view.own_skills)
        features = dict(contact_s=elapsed if rival is not None else 2.,
                        contact_risk=probability, held=float(bool(self.view.own_held)),
                        balance_load=self.view.own_balance_load, speed=hypot(body.vx,body.vy) if body else 0.,
                        strength=skills.get('strength',.7), balance=skills.get('balance',.7),
                        handling=skills.get('ball_handling',.7), dodge=float(mode=='dodge'),
                        drive=float(mode=='run_through'), brace=float(mode=='brace'),
                        pressure=self.nearest(spot,elapsed))
        if features['pressure'] is None:
            features['pressure'] = 20.
        if self.table.models is not None:
            return features, self.table.models.predict('contact',features)
        q = carrier_survival(self.view, rival, mode, self.table.tackle_rate, self.opponents)
        return features, {'continues':q, 'tackled':1-q, 'strip':0., 'fumble':0.}

    def contact_points(self, mode, probability, spot, elapsed, rival):
        _, odds = self.contact_description(mode, probability, spot, elapsed, rival)
        return (odds['continues']*self.at(spot,elapsed,pressure=0.)
                + odds['tackled']*self.at(spot,elapsed,next_tackle=True,pressure=0.)
                + odds['fumble']*self.loose(spot,elapsed)
                - odds['strip']*self.opponent_value(spot,elapsed))

    def describe(self, intent):
        contact, contact_odds = self.contact_features(intent.aim if intent.kind in ('carry','stretch') else None,
                                                      intent.contact)
        answer = dict(contact=dict(features=contact, prediction=contact_odds),
                      move=intent.contact or intent.technique or intent.kind)
        if intent.kind in ('pass', 'handoff'):
            transfer = self.transfer_features(intent)
            if transfer:
                features, odds, _ = transfer
                answer[intent.kind] = dict(features=features,prediction=odds)
        return answer
