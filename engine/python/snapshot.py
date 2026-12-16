"""CX1 wire format. Native projection and CX default record are independently versioned."""

import gzip, json, struct
from pathlib import Path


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
        coach=dict(offence=100, defence=100),
        tendencies=dict(base=1, overrides={}),
        ratings={},
        track=dict(known=False),
        abilities=dict(observed=False, mean=0, uncertainty=0),
        anatomy=dict(parts=10, unspecified=0),
        angular_rates=[0, 0, 0],
        headings=[0, 0, 0],
        pose="Empty",
        jump="Grounded",
        balance_load=0,
        reserve=1,
        contacts=[],
        settings={},
    )
    assert pack(ref) == body
    return json.loads(meta), encode(ref, extension)
