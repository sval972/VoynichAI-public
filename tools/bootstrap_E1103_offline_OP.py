"""Offline NEW vendor install and owned-context import proof; old environment untouched."""
from pathlib import Path
import sys
import subprocess
import os
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E896_common import read, write, sha, now, local
from tools.E1010_process_tree_v2 import stop_tree

spec = read('data/metadata/E1103_input_spec.json')
reg = read('data/metadata/E1103_preregistration.json')
assert all(sha(path) == digest for path, digest in reg['bindings'].items())
assert spec['actual_document_source_budget'] == 0 and spec['REAL_SOURCE_mode_implemented'] is False
assert not local(spec['vendor_target']).exists()
assert local(spec['software_wheel']).stat().st_size == spec['software_wheel_bytes']
assert sha(spec['software_wheel']) == spec['software_wheel_SHA256']
root = 'results/E1103/v1/bootstrap'
local(root).mkdir(parents=True, exist_ok=False)
with (R / 'results/E1103/.gitattributes').open('x', encoding='ascii') as handle:
    handle.write('*.bin -text -diff -whitespace\n*.txt -text -diff -whitespace\n')


def run(name, command, timeout):
    intent = root + '/' + name + '_intent.json'
    write(intent, dict(utc=now(), command=command, timeout_seconds=timeout,
        parent_pid=os.getpid(), network_permitted=False, no_document_or_original_source_API=True))
    out, err = root + '/' + name + '.stdout.bin', root + '/' + name + '.stderr.bin'
    with local(out).open('xb') as stdout, local(err).open('xb') as stderr:
        process = subprocess.Popen(command, cwd=R, stdout=stdout, stderr=stderr)
        cleanup = None; timed_out = False
        try: code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            cleanup = stop_tree(process, local(root + '/' + name + '_cleanup'))
            code = process.wait(timeout=10)
    terminal = root + '/' + name + '_terminal.json'
    write(terminal, dict(utc=now(), parent_pid=os.getpid(), child_pid=process.pid,
        command=command, returncode=code, timeout=timed_out, owned_tree_cleanup=cleanup,
        child_ended=process.poll() is not None, stdout=out, stderr=err,
        stdout_SHA256=sha(out), stderr_SHA256=sha(err), intent_SHA256=sha(intent)))
    assert code == 0 and not timed_out and process.poll() is not None
    return terminal, out


command = [spec['controller'], '-B', '-m', 'pip', '--isolated', '--disable-pip-version-check',
    'install', '--no-index', '--no-deps', '--no-compile', '--target', str(local(spec['vendor_target'])),
    '--cache-dir', str(local(spec['pip_cache'])), str(local(spec['software_wheel']))]
install_terminal, _ = run('install', command, 90)
probe_terminal, probe_output = run('probe', [spec['bundled'], '-I', '-B', '-X', 'utf8',
    str(R / 'tools/E1103_import_probe.py')], 60)
probe = read(probe_output)
assert probe['status'] == 'SOFTWARE_IMPORT_PROBE_ONLY'
assert probe['document_API_calls'] == probe['PDF_authoring_calls'] == probe['REAL_SOURCE_accesses'] == 0
library_files = {}
vendor = local(spec['vendor_target'])
for package in ['pymupdf', 'fitz']:
    directory = vendor / package
    assert directory.is_dir()
    for path in directory.rglob('*'):
        if path.suffix.lower() not in ('.py', '.pyd', '.dll'): continue
        if path.is_file(): library_files[path.relative_to(R).as_posix()] = sha(path.relative_to(R).as_posix())
metadata = vendor / 'pymupdf-1.26.3.dist-info/METADATA'
assert metadata.is_file()
library_files[metadata.relative_to(R).as_posix()] = sha(metadata.relative_to(R).as_posix())
measured = 0
for directory in [vendor, local(spec['pip_cache']), local('results/E1103')]:
    if directory.exists(): measured += sum(path.stat().st_size for path in directory.rglob('*') if path.is_file())
assert measured + spec['finish_reserve'] < spec['artifact_cap']
assert sha(spec['software_wheel']) == spec['software_wheel_SHA256']
write('data/metadata/E1103_offline_bootstrap.json', dict(utc=now(),
    status='OFFLINE_INSTALL_AND_IMPORT_PROBE_COMPLETE_NOT_READER_QUALIFIED',
    software_wheel=spec['software_wheel'], software_wheel_SHA256=spec['software_wheel_SHA256'],
    installed_target=spec['vendor_target'], selected_library_files=library_files,
    unused_launcher_not_executed_or_runtime_hashed=True,
    old_E1056_environment_path_accesses=0, document_or_source_PDF_APIs=0,
    PDF_authoring_started=False, probe=probe, install_terminal=install_terminal,
    probe_terminal=probe_terminal, all_owned_children_ended=True,
    measured_new_project_bytes=measured, artifact_cap=spec['artifact_cap'],
    no_network_or_global_environment_change=True, not_extraction_or_full_context_gate_qualification=True))
print('E1103 offline new vendor/import probe complete; no document APIs, PDF authoring or old environment access.')
