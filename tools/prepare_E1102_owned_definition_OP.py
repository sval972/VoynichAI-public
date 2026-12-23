"""Define owned fixtures and a finite relevant runtime capsule; hash traces only."""
from pathlib import Path
import sys
import ast
import importlib
import shutil
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools import E1102_io as io
from tools.E1096_runtime import records, Trace, normalized, forbidden

io.preserved()
io.guard('OP_E1102_core_qualification_v1')
core = io.read('data/metadata/E1102_owned_core_checks_v1.json')
assert core['status'] == 'PASS_OWNED_CORE_ONLY'
assert io.verify_map(core['code_hashes'])
spec = io.read(io.SPEC)
assert io.verify_map(spec['bindings'])
root = io.BASE + '/qualification/v1/flows'
io.local(root).mkdir(parents=True, exist_ok=False)
with (R / 'results/E1102/.gitattributes').open('x', encoding='ascii') as handle:
    handle.write('*.tsv -text -diff -whitespace\n*.bin -text -diff -whitespace\ncommon_ascii.txt -text -diff -whitespace\n')


def fixture(cases):
    result = []
    for ordinal, (first, draw) in enumerate(cases, 1):
        result.extend([
            f'C\t1\t{ordinal}\t{ordinal}\t0\t2\t{draw}\n',
            f'P\t1\t{ordinal}\t{ordinal}\t{ordinal}\t0\tq\tOWNED_SOURCE\t{first}\t2\t{draw}\ttrue\n'])
        if first in ('o', 'y'):
            result.append(f'Y\t1\t{ordinal}\t{ordinal}\t{ordinal}\tOWNED_RESULT\n')
        result.append(f'R\t1\t{ordinal}\t{ordinal}\t0\tOWNED_END\n')
    return ''.join(result).encode('ascii')


cases = {'balanced': [('k', 0), ('y', 5), ('o', 0), ('e', 5)],
         'positive': [('k', 0)], 'reverse': [('y', 5)]}
trace_paths = {}
for name, values in cases.items():
    trace_paths[name] = []
    for index in range(2):
        path = root + '/' + name + '_' + str(index) + '.tsv'
        with io.local(path).open('xb') as handle: handle.write(fixture(values))
        trace_paths[name].append(path)
requests = []
for name in cases:
    for mode in ('A', 'B'):
        action = 'normal'
        path = root + '/' + name + '_' + mode + '/request.json'
        output = root + '/' + name + '_' + mode + '/result.json'
        request = dict(mode=mode, owned=True, traces=trace_paths[name], seeds=[0, 1],
            expected_counts=[len(cases[name])] * 2, output=output, action=action, timeout_ms=60000)
        io.validate_request(request, mode); io.write(path, request)
        requests.append(dict(name=name, mode=mode, action=action, request=path, expected_success=True))
for mode in ('A', 'B'):
    for action in ('raise', 'missing', 'sleep'):
        name = 'fault_' + action + '_' + mode
        path = root + '/' + name + '/request.json'
        request = dict(mode=mode, owned=True, traces=trace_paths['balanced'], seeds=[0, 1],
            expected_counts=[4, 4], output=root + '/' + name + '/result.json',
            action=action, timeout_ms=15000 if action == 'sleep' else 60000)
        io.validate_request(request, mode); io.write(path, request)
        requests.append(dict(name=name, mode=mode, action=action, request=path, expected_success=False))
bad_trace = root + '/unsupported_control.tsv'
with io.local(bad_trace).open('xb') as handle:
    handle.write(fixture([('k', 0)]).replace(b'OWNED_SOURCE', b'OWNED_\x0b_SOURCE'))
for mode in ('A', 'B'):
    name = 'control_frame_' + mode
    path = root + '/' + name + '/request.json'
    request = dict(mode=mode, owned=True, traces=[bad_trace, bad_trace], seeds=[0, 1],
        expected_counts=[1, 1], output=root + '/' + name + '/result.json',
        action='normal', timeout_ms=60000)
    io.validate_request(request, mode); io.write(path, request)
    requests.append(dict(name=name, mode=mode, action='normal', request=path,
                         expected_success=False, reason='UNSUPPORTED_CONTROL_FRAME'))
for mode in ('A', 'B'):
    path = 'data/metadata/E1102_actual_request_' + mode + '.json'
    request = dict(mode=mode, owned=False, traces=spec['traces'], seeds=spec['expected_seeds'],
        expected_counts=spec['expected_selected_counts'], output=io.BASE + '/' + mode + '/result.json',
        action='normal', timeout_ms=60000)
    io.validate_request(request, mode); io.write(path, request)
io.write('data/metadata/E1102_owned_flow_plan_v1.json', dict(utc=io.now(), cases=requests,
    expected_primary={'balanced': False, 'positive': True, 'reverse': False},
    actual_trace_value_reads=0, all_trace_fixtures_OWNED_SIMULATION=True))
binary = io.BASE + '/qualification/binary_v1'
io.local(binary).mkdir(parents=True, exist_ok=False)
with io.local(binary + '/.gitattributes').open('x', encoding='ascii') as handle:
    handle.write('common_ascii.txt -text -diff -whitespace\n')
with io.local(binary + '/common_ascii.txt').open('xb') as handle:
    handle.write(b'E1102 OWNED BINARY SUMMARY\nASCII exact\r\nEND OWNED E1102\n')
io.write(binary + '/intent.json', dict(utc=io.now(), path=binary + '/common_ascii.txt',
    bytes=io.local(binary + '/common_ascii.txt').stat().st_size,
    SHA256=io.sha(binary + '/common_ascii.txt'), owned=True))

paths = set(spec['bindings']) | {io.SPEC, 'data/metadata/E1102_preregistration.json',
    'results/E1102/.gitattributes',
    'tools/E896_common.py', 'tools/E1096_runtime.py', 'tools/OP014_preparation_preservation.py',
    'tools/OP014_io.py', 'tools/OP014_contract.py', 'tools/E1096_technical_preservation.py',
    'tools/E1095_technical_preservation.py', 'tools/E1092_partial_preservation.py',
    'tools/E1086_partial_preservation.py', 'tools/E1074_partial_preservation.py',
    'tools/OP012_io.py', 'tools/E844_io.py', 'tools/E843_io.py',
    'tools/E1010_process_tree_v2.py', 'tools/run_with_storage_base_guard_v6_tree.py',
    'tools/console_ascii_bytes_v1.py', 'tools/research_checkpoint_helpers_scoped_v6_stream.py',
    'tools/research_checkpoint_helpers.py', 'tools/run_positional_inventory.py',
    'tools/project_stream_hash_OP.py', 'src/corpus/atomic_units.py', 'src/corpus/ivtff.py',
    'src/statistics/spacing.py', 'src/statistics/positional_inventory.py'}
for folder, pattern in [('tools', '*E1102*'), ('experiments', 'E1102*'),
                        ('data/metadata', 'E1102*'), (root, '*'), (binary, '*')]:
    paths.update(path.relative_to(R).as_posix() for path in (R / folder).rglob(pattern)
                 if path.is_file() and path.suffix not in ('.pyc', '.pyo'))
old = io.read('data/metadata/OP014_stage_profile_v1.json')['profile']
mapping = records(old['runtime_records'])
declarations = []
names = set()
for path in sorted(paths):
    if not path.endswith('.py'): continue
    for node in ast.walk(ast.parse(io.local(path).read_text(encoding='utf-8'))):
        modules = [item.name for item in node.names] if isinstance(node, ast.Import) else (
            [node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
        for name in modules:
            top = name.split('.')[0]
            if top in ('tools', 'src'): continue
            assert top in sys.stdlib_module_names and top not in ('fitz', 'pypdf', 'pymupdf')
            names.add(name); declarations.append(dict(project_file=path, module=name))
trace = Trace(); origins = []
for name in sorted(names):
    module = importlib.import_module(name)
    origin = getattr(module.__spec__, 'origin', None)
    file = getattr(module, '__file__', None)
    row = dict(module=name, spec_origin=origin, file=None)
    if file is not None:
        path = normalized(file); assert not forbidden(path)
        digest = trace.digest(path, 'EXPLICIT_STDLIB_DEFINITION')
        if path in mapping: assert mapping[path] == digest
        else: mapping[path] = digest
        row.update(file=path, SHA256=digest)
    else:
        assert origin in ('built-in', 'frozen')
    origins.append(row)
runtime = [dict(path=path, sha256=digest) for path, digest in sorted(mapping.items())]
git_path = normalized(str(Path(shutil.which('git')).resolve()))
assert not forbidden(git_path)
mapping[git_path] = trace.digest(git_path, 'EXPLICIT_LOCAL_GIT_EXECUTABLE')
runtime = [dict(path=path, sha256=digest) for path, digest in sorted(mapping.items())]
records(runtime)
assert all(mapping[item['path']] == item['sha256'] for item in old['runtime_records'])
origins_path = 'data/metadata/E1102_explicit_stdlib_origins_v1.json'
io.write(origins_path, dict(utc=io.now(), declarations=declarations, module_origins=origins,
    definition_digest_trace=trace.events, total_selected_runtime_records=len(runtime),
    inherited_runtime_records=len(old['runtime_records']),
    scope='DIRECT_DECLARATIONS_OF_SELECTED_FILES_NOT_ALL_TRANSITIVE_IMPORTS_OR_OS',
    actual_trace_value_reads=0, opaque_trace_hash_reads=True))
paths.add(origins_path)
binding_records = [dict(path=io.local(path).as_posix(), sha256=io.sha(path))
                   for path in sorted(paths, key=lambda p: io.local(p).as_posix())]
records(binding_records)
profile = dict(schema=1, roles=old['roles'], interpreter=old['interpreter'],
    inherited_records=old['runtime_records'], runtime_records=runtime, binding_records=binding_records)
io.write(io.PROFILE, dict(utc=io.now(), profile=profile,
    git_executable=git_path, git_executable_SHA256=mapping[git_path],
    Git_dependencies_configuration_and_OS_not_fully_fingerprinted=True,
    local_program_data_only=True, reused_context_enum_not_HTML_source_access=True,
    direct_selected_origins=origins_path, direct_selected_origins_SHA256=io.sha(origins_path)))
paths.add(io.PROFILE)
io.write(io.OWNED, dict(utc=io.now(), bindings={path: io.sha(path) for path in sorted(paths)},
    no_actual_trace_value_parse=True, opaque_trace_hash_file_IO=True))
print('E1102 owned fixtures/profile defined;', len(runtime), 'runtime files; no actual trace-value parsing.')
