"""CX1 wire format. Native projection and CX default record are independently versioned."""

import gzip, json, struct


def pack(obj):
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def encode(reference, extension):
    return b"CX1\n" + b"".join(
        struct.pack("<Q", len(payload)) + payload
        for payload in (pack(reference), pack(extension))
    )


def decode(data):
    if data[:4] != b"CX1\n":
        raise ValueError("bad version")
    items = []
    off = 4
    for _ in range(2):
        (n,) = struct.unpack_from("<Q", data, off)
        off += 8
        items.append(json.loads(data[off : off + n]))
        off += n
    if off != len(data) or encode(*items) != data:
        raise ValueError("noncanonical snapshot")
    return items


def harvest(path):
    meta, body = gzip.decompress(path.read_bytes()).split(b"\n", 1)
    ref = json.loads(body)
    # A shared default row applies to every player/pair. No inferred observations.
    extension = dict(
        schema="cx.defaults.1",
        rules="section13",
        coach=dict(offence=100, defence=100, policy=None),
        public_extra=dict(personnel=[], history=[], opponent_frequencies={}),
        handling_shape="Unspecified",
        throw=None,
        signals=[],
        tendencies=dict(base=1, overrides={}),
        ratings={},
        track=dict(
            known=False,
            position=[0] * 3,
            velocity=[0] * 3,
            position_sd=[0] * 3,
            velocity_sd=[0] * 3,
            captured=0,
            delivered=0,
        ),
        abilities=dict(observed=False, mean=0, uncertainty=0),
        anatomy=dict(
            parts=10,
            hand_height=[0, 0],
            com_height=0,
            eye_height=0,
            centre_of_mass=[0] * 3,
            balance_moment=[0] * 3,
            segment=dict(
                start=[0] * 3, end=[0] * 3, velocity=[0] * 3, mass=0, radius=0
            ),
        ),
        angular_rates=[0, 0, 0],
        headings=[0, 0, 0],
        pose="Empty",
        next_pose="Empty",
        transition=0,
        jump="Grounded",
        balance_load=0,
        reserve=1,
        contacts=[],
        settings=dict(
            coaches_on_roster=None,
            call_on_toss=None,
            call_on_period_start=None,
            redirect=None,
            long_conversion=None,
        ),
    )
    assert pack(ref) == body
    return json.loads(meta), encode(ref, extension)
