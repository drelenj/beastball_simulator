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
