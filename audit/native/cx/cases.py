"""Small constructed witnesses for the C0 claims, never installed in Native."""

from native.perception import visibility
from .reference import driver, F, dump


def shot(finishing):
    p = driver(F, 1).port
    s, e = p.m.s, p.m.e
    s.phase = p.types.Phase.LIVE
    s.restart = None
    s.now = 60000
    s.owner = e.possession.pp = "A"
    for q in s.players.values():
        q.x = q.y = 35.0
    a = next(
        a
        for a in s.players.values()
        if a.active and a.role == "field" and a.team == "A"
    )
    sg = s.attack_sign("A")
    a.x, a.y = s.attack_goal("A") - sg * 9, 50.0
    s.ball = p.types.Ball(
        mode=p.types.BallMode.CONTROLLED, carrier=a.id, x=a.x, y=50, z=1.5, scoring=True
    )
    assert e.release(a.id, (40 * sg, 0, -12), "shot")
    if finishing:
        s.phase = p.types.Phase.FLIGHT
        s.tail_owner = "A"
    result = []
    for _ in range(100):
        prev = s.ball.vz
        events = p.m.advance_ball(5, {})
        s.now += 5
        if prev < 0 < s.ball.vz:
            result.append("bounced")
        for event in events:
            result.append(event.kind)
            if event.kind == "goal":
                e.goal("B", event.data["y"], event.data["z"])
                return result, s.score
            if event.kind == "ground":
                return result, s.score
    raise AssertionError(result)


if __name__ == "__main__":
    v = visibility(
        [("observer", 0, 0, 1.8, False)],
        [("tall", 10, 0, 0), ("head", 10, 0, 3.2)],
        [("short", 5, 0, 0, 2.0, 0.45)],
    )
    assert v.tolist() == [[False, True]]
    a, b = shot(False), shot(True)
    print(a, b)
    assert a[0] == ["bounced", "goal"] and a[1]["A"] == 2 and b[0] == ["ground"]
    dump("cases", dict(tall=v.tolist(), live=a, expiry=b))
