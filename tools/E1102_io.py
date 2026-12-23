"""Local program-data stages only; no network, image, PDF or native corpus reader."""
from pathlib import Path
import json
import os
import sys
from tools.E896_common import R, local, sha, write, now
from tools.E1096_runtime import gate

BASE = 'results/E1102/v1'
SPEC = 'data/metadata/E1102_input_spec.json'
PROFILE = 'data/metadata/E1102_stage_profile_v1.json'
OWNED = 'data/metadata/E1102_owned_manifest_v1.json'
FREEZE = 'data/metadata/E1102_code_freeze.json'
FINAL_TAG = 'OP_E1102_final_v1'


def unique(pairs):
    result = {}
    for key, value in pairs:
        assert key not in result
        result[key] = value
    return result


def strict(raw):
    def reject(value): raise ValueError('nonfinite JSON')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique, parse_constant=reject)


def read(path):
    return strict(local(path).read_bytes())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def supported_frame(raw):
    assert type(raw) is bytes
    return all(value in (9, 10) or 32 <= value <= 126 for value in raw)


def guard(tag):
    result = read('logs/storage_resume_2026_10_03/' + tag + '_guard.json')
    assert type(result['worker_returncode']) is int and result['worker_returncode'] == 0
    assert result['stop_reason'] is None and result['storage_events'] == []
    return result


def preserved():
    from tools.OP014_preparation_preservation import check
    assert check()
    return True


def verify_map(bindings):
    assert type(bindings) is dict and bindings
    assert all(sha(path) == digest for path, digest in bindings.items())
    return True


def verify(manifest=FREEZE):
    assert manifest in (OWNED, FREEZE)
    verify_map(read(manifest)['bindings'])
    preserved()
    result = gate(read(PROFILE)['profile'], 'ORDINARY_HTML', 'use_default', lambda: True)
    assert result['gate_pass'] is True
    return True


def validate_request(request, mode=None):
    assert type(request) is dict and set(request) == {
        'mode', 'owned', 'traces', 'seeds', 'expected_counts', 'output', 'action', 'timeout_ms'}
    assert request['mode'] in ('A', 'B')
    if mode is not None: assert mode == request['mode']
    assert type(request['owned']) is bool
    assert type(request['traces']) is list and len(request['traces']) == 2
    assert type(request['seeds']) is list and len(request['seeds']) == 2
    assert all(type(value) is int for value in request['seeds'])
    assert type(request['expected_counts']) is list and len(request['expected_counts']) == 2
    assert all(type(value) is int and value >= 0 for value in request['expected_counts'])
    assert type(request['timeout_ms']) is int and 100 <= request['timeout_ms'] <= 60000
    assert request['action'] in ('normal', 'raise', 'missing', 'sleep')
    assert type(request['output']) is str
    for path in request['traces'] + [request['output']]:
        assert type(path) is str and path and '\\' not in path and ':' not in path
        assert all(part not in ('', '.', '..') for part in path.split('/'))
        local(path)
    if request['owned']:
        root = local(BASE + '/qualification/v1/flows')
        assert all(local(path).is_relative_to(root) for path in request['traces'] + [request['output']])
    else:
        spec = read(SPEC)
        assert request['traces'] == spec['traces'] and request['seeds'] == spec['expected_seeds']
        assert request['expected_counts'] == spec['expected_selected_counts']
        assert request['action'] == 'normal' and request['timeout_ms'] == 60000
        assert request['output'] == BASE + '/' + request['mode'] + '/result.json'
    return True


def compute(implementation, request):
    spec = read(SPEC)
    sources = [local(path).read_text(encoding='utf-8') for path in spec['source_files'][:3]]
    table = implementation.source_table(*sources)
    views = []
    for path, seed, count in zip(request['traces'], request['seeds'], request['expected_counts']):
        data = local(path).read_bytes()
        assert supported_frame(data)
        value = implementation.analyze(data, seed, table, spec['trace_byte_cap'], spec['trace_row_cap'])
        assert value['summary']['selected'] == count
        views.append(value)
    return dict(views=views, primary=all(view['summary']['primary'] for view in views),
                P1=all(view['summary']['P1_original_gate_consistent'] for view in views),
                P2=any(view['summary']['P2_any_discordance'] for view in views))


def completed_actor(record, request, mode):
    assert type(record) is dict and record['mode'] == mode
    assert record['owned'] is request['owned'] and record['status'] == 'COMPLETE'
    assert type(record['pid']) is int and type(record['parent_pid']) is int
    gate_result = record['gate']
    assert gate_result['gate_pass'] is True
    assert type(gate_result['callback_entries']) is int and gate_result['callback_entries'] == 1
    assert gate_result['input_capsule_accepted'] is True
    assert gate_result['runtime_check_complete'] is True
    assert record['request_SHA256'] == sha(record['request'])
    assert canonical(read(record['request'])) == canonical(request)
    expected = read(PROFILE)['profile']
    required = {item['path'] for item in expected['runtime_records'] + expected['binding_records']}
    for phase in ('BEFORE', 'AFTER'):
        seen = [event['path'] for event in gate_result['selected_file_trace']
                if event['phase'] == phase and event['kind'] == 'FILE_OPEN']
        assert len(seen) == len(set(seen)) and set(seen) == required
    assert type(record['value']) is dict
    assert set(record['value']) == {'views', 'primary', 'P1', 'P2'}
    assert all(type(record['value'][key]) is bool for key in ('primary', 'P1', 'P2'))
    return True
