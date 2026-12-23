"""Complete real worker entry on invented traces; no actual trace-value analysis."""
from pathlib import Path
import sys
import copy
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools import E1102_io as io
from tools.E1102_driver import run_actor, compare

io.guard('OP_E1102_owned_definition_v1')
assert io.verify(io.OWNED)
plan = io.read('data/metadata/E1102_owned_flow_plan_v1.json')
terminals = []
results = {}
root = io.BASE + '/qualification/v1/flows'
for case in plan['cases']:
    request = io.read(case['request'])
    terminal_path = root + '/' + case['name'] + '_' + case['mode'] + '_terminal.json'
    terminal, success = run_actor(case['mode'], case['request'], terminal_path)
    assert terminal['child_ended'] is True
    if case['expected_success']:
        assert success and terminal['returncode'] == 0 and terminal['timeout'] is False
        result = io.read(request['output'])
        assert result['value']['primary'] is plan['expected_primary'][case['name']]
        assert result['value']['P1'] is True and result['value']['P2'] is True
        results[(case['name'], case['mode'])] = result
    else:
        assert not success and not terminal['result_exists']
        callback = io.read(request['output'] + '.callback.json')
        assert callback['pid'] == terminal['child_pid'] and callback['owned'] is True
        if case['action'] == 'raise': assert terminal['returncode'] != 0 and not terminal['timeout']
        if case['action'] == 'missing': assert terminal['returncode'] == 0 and not terminal['timeout']
        if case['action'] == 'sleep':
            assert terminal['timeout'] is True
            assert terminal['owned_tree_cleanup']['status'] == 'OWNED_SNAPSHOT_TREE_TERMINATED'
            assert terminal['owned_tree_cleanup']['root_ended'] is True
        if case.get('reason') == 'UNSUPPORTED_CONTROL_FRAME':
            assert terminal['returncode'] != 0 and terminal['timeout'] is False
    terminals.append(dict(path=terminal_path, SHA256=io.sha(terminal_path), **case))
for name in plan['expected_primary']:
    assert compare(results[(name, 'A')], results[(name, 'B')])
good = results[('balanced', 'B')]
bad = copy.deepcopy(good); bad['value']['views'][0]['ledger'][0]['draw'] += 1
try: compare(results[('balanced', 'A')], bad)
except AssertionError: pass
else: raise AssertionError('corrupt full ledger accepted')
bad = copy.deepcopy(good); bad['gate']['callback_entries'] = True
try: io.completed_actor(bad, io.read(bad['request']), 'B')
except AssertionError: pass
else: raise AssertionError('boolean callback count accepted')
bad = copy.deepcopy(good); bad['gate']['selected_file_trace'].pop()
try: io.completed_actor(bad, io.read(bad['request']), 'B')
except AssertionError: pass
else: raise AssertionError('missing selected trace accepted')

request = io.read(plan['cases'][0]['request'])
invalid = []
for key, value in [('owned', 1), ('mode', 'C'), ('seeds', [True, 1]),
                   ('expected_counts', [True, 4]), ('timeout_ms', True),
                   ('timeout_ms', 60001), ('traces', ['../outside', '../outside']),
                   ('output', 'results/E1102/../outside/result.json')]:
    item = copy.deepcopy(request); item[key] = value; invalid.append(item)
item = copy.deepcopy(request); item['extra'] = 1; invalid.append(item)
for item in invalid:
    try: io.validate_request(item)
    except (AssertionError, ValueError): pass
    else: raise AssertionError('invalid owned request accepted')
actual = io.read('data/metadata/E1102_actual_request_A.json')
for action in ('raise', 'missing', 'sleep'):
    bad = copy.deepcopy(actual); bad['action'] = action
    try: io.validate_request(bad)
    except AssertionError: pass
    else: raise AssertionError('owned fault accepted for actual request')
try: io.validate_request(actual, 'B')
except AssertionError: pass
else: raise AssertionError('wrong actual actor accepted')
for raw in [b'{"a":1,"a":2}', b'{"a":NaN}', b'\xff']:
    try: io.strict(raw)
    except (AssertionError, ValueError, UnicodeError): pass
    else: raise AssertionError('bad JSON accepted')
for value in range(256):
    assert io.supported_frame(bytes([value])) is (value in (9, 10) or 32 <= value <= 126)
assert io.verify(io.OWNED)
io.write('data/metadata/E1102_worker_qualification_v1.json', dict(utc=io.now(),
    status='PASS_ACTUAL_OWNED_WORKER_ENTRY', terminals=terminals,
    successful_fresh_actors=6, failed_missing_timedout_actor_controls=6,
    unsupported_control_frame_actor_refusals=2, singleton_byte_boundary_cases=256,
    both_actor_positions_tested=True, full_ledger_pairs_compared=3,
    result_corruptions_refused=3, invalid_owned_requests_refused=len(invalid),
    actual_fault_modes_and_wrong_actor_refused=4, malformed_JSON_refused=3,
    all_owned_children_ended=True, actual_trace_value_reads=0,
    Java_executions=0, native_or_holdout_reads=0,
    owned_manifest_SHA256=io.sha(io.OWNED),
    bindings={path: io.sha(path) for path in [io.OWNED, io.PROFILE,
        'tools/E1102_worker.py', 'tools/E1102_driver.py', 'tools/E1102_io.py',
        'tools/qualify_E1102_workers_OP.py', 'data/metadata/E1102_owned_flow_plan_v1.json']}))
print('E1102 owned full worker qualification PASS; 14 children ended; actual trace values0.')
