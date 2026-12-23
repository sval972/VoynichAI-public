"""Owned stage runtime checks before source calls; external chain proves context."""
import os
from tools import E1081_io as io
MANIFEST='data/metadata/E1081_owned_preflight_manifest.json'
def run(stage):
    assert stage in ['network','decoder'];m=io.read(MANIFEST)
    for p,h in m['bindings'].items():assert io.sha(p)==h,p
    runtime=io.network_runtime()if stage=='network'else io.runtime()
    assert runtime==m[stage+'_runtime_files']
    marker=m['owned_marker'];assert io.sha(marker['path'])==marker['SHA256']and io.local(marker['path']).read_bytes()==b'E1081 OWNED NO NETWORK PREFLIGHT\n'
    for t in io.read(io.SPEC)['targets']:assert not io.local(t['raw_root']).exists()
    assert not io.local(io.BASE+'/request_intent.json').exists()
    from tools.E1074_partial_preservation import check
    assert check()
    io.write(io.BASE+'/owned_contexts/'+stage+'_result.json',dict(utc=io.now(),creator_pid=os.getpid(),stage=stage,manifest_SHA256=io.sha(MANIFEST),runtime_files=runtime,owned_marker_SHA256=io.sha(marker['path']),source_requests=0))
    print('E1081 owned '+stage+' runtime/marker preflight passed; zero source requests.')
def validate():
    from tools.E1081_context import validate_capture
    m=io.read(MANIFEST)
    for stage in ['network','decoder']:
        plan=io.read('data/metadata/E1081_'+stage+'_preflight_tool_arguments.json');chain=io.read(io.BASE+'/owned_contexts/'+stage+'_original_tool_chain.json')
        assert plan['sandbox_permissions']==('require_escalated'if stage=='network'else'use_default')
        validate_capture(chain,plan);g=io.guard('OP_E1081_'+stage+'_preflight_v1');v=io.read(io.BASE+'/owned_contexts/'+stage+'_result.json')
        assert v['creator_pid']==g['worker_pid']and v['stage']==stage and v['source_requests']==0 and v['runtime_files']==m[stage+'_runtime_files']and v['manifest_SHA256']==io.sha(MANIFEST)
    return True
