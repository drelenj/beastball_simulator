"""Record the full RB-3.22 gate game which the maintained suite already plays."""
import json
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def capture_compatibility_result(request, monkeypatch):
    if request.node.name != 'test_real_seed_1_with_recorded_tackle_limit_reproduces_the_rb321_soak_gate':
        return
    from native.run import MatchDriver
    original = MatchDriver.result

    def observed(driver, *args, **kwargs):
        result = original(driver, *args, **kwargs)
        if result['status'] == 'final':
            fields = ('score', 'trace_hash', 'state_hash', 'config_digest', 'steps', 'live_ms', 'status')
            data = {'compatibility': {key: result[key] for key in fields}, 'test': request.node.nodeid}
            path = Path(__file__).with_name('gates') / 'compatibility.json'
            path.write_text(json.dumps(data, indent=2) + '\n')
        return result

    monkeypatch.setattr(MatchDriver, 'result', observed)
