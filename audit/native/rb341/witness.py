"""Record boundary classifications before the engine clears the ball."""
from native.geometry import body_out


def watch_boundary(engine):
    boundary = engine.boundary
    records = []

    def observe(x=None, y=None, carrier=None):
        s = engine.s
        ball = s.ball
        holder = carrier or ball.carrier
        t = len(engine.log)
        if holder:
            kind = 'carrier' if carrier or body_out(s.players[holder]) else 'held_ball'
        else:
            kind = ball.mode.value
        result = boundary(x,y,carrier)
        for row in engine.log[t:]:
            if row['event'] == 'boundary':
                crossing = row['data']['crossing']
                records.append(dict(kind=kind, live_ms=row['live_ms'], crossing=crossing,
                                    line='end_line' if crossing[0] in (0,100) else 'sideline',
                                    last_touch=row['data']['last_touch'], event_id=row['id']))
                break
        return result

    engine.boundary = observe
    return records
