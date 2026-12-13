"""Timestamped public ball cues for committed run-by decisions."""
from collections import deque


BALL_EVENTS = frozenset((
    'control', 'release', 'restart_release', 'handoff_complete', 'handoff_fumble',
    'strip', 'c3_strip_in_wind_up', 'touch', 'frame_contact', 'tackle_count',
    'c3_grounding', 'boundary', 'restart_awarded', 'goal', 'period_end', 'hunt_start',
))


class ReadBallSignals:
    def __init__(self, latency_ms):
        self.latency_ms = latency_ms
        self.cursor = 0
        self.pending = deque()
        self.delivered = None
        self.latest = None

    def advance(self, log, now):
        for row in log[self.cursor:]:
            if row['event'] not in BALL_EVENTS:
                continue
            self.latest = {k: row[k] for k in ('id', 'event', 't_ms', 'ball_mode', 'carrier')}
            self.pending.append((row['t_ms'], row['ball_mode'], row['carrier']))
        self.cursor = len(log)
        while self.pending and self.pending[0][0] + self.latency_ms <= now:
            self.delivered = self.pending.popleft()

    def cue(self, frame):
        if frame is None or frame.read_ball is None:
            return self.delivered
        if self.delivered is not None and self.delivered[0] > frame.captured_ms:
            return self.delivered
        return frame.captured_ms, *frame.read_ball
