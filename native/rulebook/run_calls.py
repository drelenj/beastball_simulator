"""Lossless team shouts on the native perception clock."""
from collections import deque
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class RunSignal:
    kind: str
    team: str
    runner: str
    carrier: str
    run_id: str
    sent_ms: int
    due_ms: int
    expires_ms: int
    exchange: tuple | None = None
    exchange_ms: int | None = None
    read_ms: int | None = None


class RunCalls:
    def __init__(self, latency_ms):
        self.latency_ms = latency_ms
        self.pending = deque()
        self.calls = {}
        self.answers = {}
        self.audit = []

    def send(self, kind, team, runner, carrier, run_id, now, expires, **payload):
        signal = RunSignal(kind, team, runner, carrier, run_id, now, now + self.latency_ms,
                           expires, **payload)
        self.pending.append(signal)
        self.audit.append(dict(asdict(signal), event='sent', t_ms=now))

    def advance(self, now):
        while self.pending and self.pending[0].due_ms <= now:
            signal = self.pending.popleft()
            self.audit.append(dict(asdict(signal), event='delivered', t_ms=signal.due_ms,
                                   latency_ms=signal.due_ms - signal.sent_ms))
            if signal.kind == 'answer':
                self.answers[signal.run_id] = signal
            elif signal.kind == 'cancel':
                call = self.calls.get(signal.runner)
                if call is not None and call.run_id == signal.run_id:
                    del self.calls[signal.runner]
                self.answers.pop(signal.run_id, None)
            else:
                self.calls[signal.runner] = signal
        for book in (self.calls, self.answers):
            for key in tuple(book):
                if book[key].expires_ms < now:
                    del book[key]

    def heard(self, team, athlete, now, own_run=None):
        self.advance(now)
        calls = tuple(call for call in self.calls.values()
                      if call.team == team and call.carrier == athlete)
        answer = self.answers.get(own_run)
        if answer is not None and (answer.runner != athlete or answer.team != team):
            answer = None
        return calls, answer

    def state(self):
        return dict(pending=[asdict(s) for s in self.pending],
                    calls={k: asdict(s) for k, s in self.calls.items()},
                    answers={k: asdict(s) for k, s in self.answers.items()})
