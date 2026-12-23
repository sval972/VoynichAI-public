"""Owned no-network runtime/marker check; external exact chain establishes context."""
import os
from tools import E1084_io as io
MANIFEST='data/metadata/E1084_owned_network_preflight_manifest.json'
def run():
    m=io.read(MANIFEST)
    for p,h in m['bindings'].items():assert io.sha(p)==h,p
    assert io.runtime()==m['runtime_files']and io.sha(m['marker'])==m['marker_SHA256']and io.local(m['marker']).read_bytes()==b'E1084 OWNED NO NETWORK PREFLIGHT\n'
    assert not io.local(io.read(io.SPEC)['raw_root']).exists()and not io.local(io.BASE+'/request_intent.json').exists()
    from tools.E1074_partial_preservation import check
    assert check()
    io.write(io.BASE+'/owned_context/network_result.json',dict(utc=io.now(),creator_pid=os.getpid(),runtime_files=m['runtime_files'],manifest_SHA256=io.sha(MANIFEST),source_requests=0));print('E1084 owned relevant network/HTMLParser runtime and marker passed in prospective context; zero GETs.')
def validate():
    from tools.E1084_context import validate_capture
    plan=io.read('data/metadata/E1084_network_preflight_tool_arguments.json');validate_capture(io.read(io.BASE+'/owned_context/network_original_tool_chain.json'),plan);assert plan['sandbox_permissions']=='require_escalated';g=io.guard('OP_E1084_network_preflight_v1');v=io.read(io.BASE+'/owned_context/network_result.json');m=io.read(MANIFEST)
    assert v['creator_pid']==g['worker_pid']and v['runtime_files']==m['runtime_files']and v['manifest_SHA256']==io.sha(MANIFEST)and v['source_requests']==0
    return True
