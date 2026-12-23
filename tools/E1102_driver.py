"""Owned-child process controller; exact records, finite deadlines, complete rereads."""
import subprocess
import sys
import os
from tools import E1102_io as io
from tools.E1010_process_tree_v2 import stop_tree


def run_actor(mode, request_path, terminal_path):
    request = io.read(request_path)
    io.validate_request(request, mode)
    assert mode in ('A', 'B') and not io.local(terminal_path).exists()
    output = io.local(request['output'])
    assert not output.exists()
    stdout_path, stderr_path = terminal_path + '.stdout.bin', terminal_path + '.stderr.bin'
    io.local(terminal_path).parent.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, '-B', '-X', 'utf8', 'tools/E1102_worker.py', mode, request_path]
    with io.local(stdout_path).open('xb') as stdout, io.local(stderr_path).open('xb') as stderr:
        started = io.now()
        process = subprocess.Popen(command, cwd=io.R, stdout=stdout, stderr=stderr)
        timed_out = False
        cleanup = None
        try:
            code = process.wait(timeout=request['timeout_ms'] / 1000)
        except subprocess.TimeoutExpired:
            timed_out = True
            cleanup = stop_tree(process, io.local(terminal_path + '.tree_cleanup'))
            code = process.wait(timeout=10)
            assert cleanup['status'] in ('OWNED_SNAPSHOT_TREE_TERMINATED', 'ALREADY_ENDED')
    record = dict(utc=io.now(), started_utc=started, command=command,
        parent_pid=os.getpid(), child_pid=process.pid, child_ended=process.poll() is not None,
        returncode=code, timeout=timed_out, request=request_path,
        request_SHA256=io.sha(request_path), stdout=stdout_path, stderr=stderr_path,
        stdout_SHA256=io.sha(stdout_path), stderr_SHA256=io.sha(stderr_path),
        result=request['output'], result_exists=output.is_file(),
        result_SHA256=io.sha(request['output']) if output.is_file() else None,
        owned_tree_cleanup=cleanup,
        no_direct_descendant_launch_in_frozen_worker_entry=True)
    io.write(terminal_path, record)
    success = not timed_out and code == 0 and output.is_file()
    if success:
        result = io.read(request['output'])
        io.completed_actor(result, request, mode)
        assert result['pid'] == process.pid and result['parent_pid'] == os.getpid()
    return record, success


def compare(left, right):
    assert io.canonical(left['value']) == io.canonical(right['value'])
    return True
