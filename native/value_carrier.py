"""Expected possession points from PRISM beliefs and public league samples."""
from math import hypot

from . import cognition_rb3 as rb, paired_policy as paired
from .ladder import catch_capacity, catch_exponent, pass_target
from .throw_speed import release_speed
from .turnovers import projected

GATHER_S = .35
FRESH_POSSESSION_MS = 30_000
PASS_MISS = .4  # The Native receiver-safe release model's design miss.
PRESSURE_M = 3.
BALL_RADIUS_M = .1075
LOOSE_VALUE = 0.  # No established possession to credit before recovery.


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

    def carry(self, aim):
        if aim is None:
            return self.at(self.start)
        dx, dy = aim[0] - self.start[0], aim[1] - self.start[1]
        distance = hypot(dx, dy)
        if distance < 1e-6:
            return self.at(self.start)
        direction = dx / distance, dy / distance
        horizon = min(distance, rb.CARRY_FREE_MAX_M)
        reachable = rb.free_run_m(self.view, self.opponents, aim)
        spot = tuple(a + reachable * u for a, u in zip(self.start, direction))
        seconds = rb.time_to_cover(self.view, reachable, direction)
        probability = unit_interval(reachable / horizon)
        return (probability * self.at(spot, seconds)
                + (1. - probability) * self.at(spot, seconds, next_tackle=True, pressure=0.))

    def shoot(self, plan):
        return paired.shot_points(self.view, plan, scoring_table=True)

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

    def transfer(self, receiver, aim, *, handoff=False, speed=None, height=1.6):
        view = self.view
        track = self.known.get(receiver)
        if track is None or aim is None:
            return 0.
        if handoff:
            from .rulebook.handoff_block import handoff_delay_ms

            exchange_time = handoff_delay_ms(dict(view.own_skills).get('ball_handling', .7)) / 1000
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
            return complete * self.at(spot, elapsed, pressure=pressure) + (1. - complete) * LOOSE_VALUE
        distance = hypot(aim[0] - self.start[0], aim[1] - self.start[1])
        speed = self.speed(receiver, distance) if speed is None else speed
        margin, flight, interception = paired.arrival_clearance(
            view, aim, speed, height, self.opponents, details=True)
        if flight is None:
            return 0.
        wing = rb.LANE_MARGIN_M
        intercepted = unit_interval((wing - margin) / (2. * wing))
        complete = (1. - intercepted) * self.security(receiver, speed, PASS_MISS)
        loose = 1. - intercepted - complete
        elapsed = rb.release_time_s(view) + flight + GATHER_S
        caught = projected(track, view, elapsed)
        ix, iy = interception
        intercept_time = rb.release_time_s(view) + flight * hypot(ix - view.x, iy - view.y) / distance
        pressure = min((hypot(x - ix, y - iy) for x, y in
                        (projected(mate, view, intercept_time) for mate in self.known.values()
                         if mate.team == view.team and mate.role != 'archer')),
                       default=hypot(view.x - ix, view.y - iy))
        pressure = min(pressure, hypot(view.x - ix, view.y - iy))
        opposing = self.table.value(hypot(view.own_goal_x - ix, iy - 50.), abs(iy - 50.),
                                    0, FRESH_POSSESSION_MS, pressure)
        return complete * self.at(caught, elapsed) + loose * LOOSE_VALUE - intercepted * opposing
