"""Explicit Native K10 adapter. Never copy an OVR, alias a missing ability or insert a neutral placeholder."""

from _cx import Rating

NAMES = {
    "BowAccuracy": "archery_accuracy",
    "LiveBallPursuit": "live_ball_pursuit",
    "InAirPursuit": "in_air_ball_pursuit",
}


def key(name):
    return NAMES.get(
        name,
        "".join(
            ("_" if i and c.isupper() else "") + c.lower() for i, c in enumerate(name)
        ),
    )


def import_k10(match, teams):
    expected = []
    for team, roster in teams.items():
        for person in roster.athletes:
            values = dict(person.values)
            origin = dict(person.sources)
            ratings = {}
            for name, code in Rating.__members__.items():
                field = key(name)
                if field not in values or field in person.defaults:
                    continue
                source = origin.get(field, "")
                if "fallback" in source or source == "neutral":
                    continue
                if "ovr" in source.lower():
                    raise ValueError(source)
                ratings[code] = values[field]
            for required in (
                Rating.Speed,
                Rating.Agility,
                Rating.Acceleration,
                Rating.ThrowPower,
                Rating.ThrowAccuracy,
                Rating.Catching,
                Rating.Vision,
            ):
                if required not in ratings:
                    raise ValueError((person.source_id, required))
            match.add(
                team + ":" + person.source_id,
                team,
                person.role,
                ratings,
                values["height_m"],
                values["reach_m"],
                values["standing_reach_m"],
                values["mass_kg"],
            )
            expected.append(ratings)
    match.index()
    return expected
