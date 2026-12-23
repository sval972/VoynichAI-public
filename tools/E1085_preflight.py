"""Owned local no-network checks; external tool capture establishes execution context."""
import os,copy,re
from tools import E1085_io as io
MANIFEST='data/metadata/E1085_owned_preflight_manifest.json'

def valid_capsule(rows):
    assert type(rows)is list and rows
    paths=[]
    for row in rows:
        assert type(row)is dict and set(row)=={'path','sha256'}
        assert type(row['path'])is str and row['path']and type(row['sha256'])is str and re.fullmatch('[0-9a-f]{64}',row['sha256'])
        paths.append(row['path'])
    assert paths==sorted(set(paths))
    return True

def qualify_capsules():
    n,d=io.network_runtime(),io.decoder_runtime()
    assert valid_capsule(n)and valid_capsule(d)
    nd={r['path']:r['sha256']for r in n};dd={r['path']:r['sha256']for r in d}
    assert all(dd.get(p)==h for p,h in nd.items())
    launcher=[p for p in dd if p.replace('\\','/').endswith('/envs/E1056_pdf2/bin/pymupdf.exe')]
    assert len(launcher)==1 and launcher[0]not in nd
    assert any('pypdf'in p for p in dd)and any('E1056_pdf2'in p for p in dd)
    good=[dict(path='OWNED/a',sha256='a'*64),dict(path='OWNED/b',sha256='b'*64)]
    assert valid_capsule(good)
    bad=[None,[],good[::-1],good+[good[0]],dict(good[0])]
    for key,value in [('path',None),('sha256','bad'),('sha256',True)]:
        v=copy.deepcopy(good);v[0][key]=value;bad.append(v)
    v=copy.deepcopy(good);v[0]['extra']=1;bad.append(v)
    for value in bad:
        try:valid_capsule(value);raised=False
        except Exception:raised=True
        assert raised
    return dict(capsule_cases=1+len(bad),network_files=len(n),decoder_files=len(d),network_subset_identical=True,console_launcher_retained_decoder_only=True)

def run(stage):
    assert stage in ['network','decoder'];m=io.read(MANIFEST)
    for p,h in m['bindings'].items():assert io.sha(p)==h,p
    assert valid_capsule(m[stage+'_runtime_files'])and io.stage_runtime(stage)==m[stage+'_runtime_files']
    marker=m['owned_marker'];assert io.sha(marker['path'])==marker['SHA256']and io.local(marker['path']).read_bytes()==b'E1085 OWNED NO NETWORK PREFLIGHT\n'
    for name in ['data/metadata/E1070_image_delivery_stop.json','data/metadata/E1073_pre_request_runtime_stop.json']:
        assert all(not io.local(p).exists()for p in io.read(name)['original_missing_paths'])
    assert not io.local(io.read(io.SPEC)['raw_root']).exists()and not io.local(io.BASE+'/request_intent.json').exists()
    io.write(io.BASE+'/owned_contexts/'+stage+'_result.json',dict(utc=io.now(),creator_pid=os.getpid(),stage=stage,manifest_SHA256=io.sha(MANIFEST),runtime_files=m[stage+'_runtime_files'],owned_marker_SHA256=io.sha(marker['path']),source_requests=0,no_runtime_context_inferred_from_worker=True))
    print('E1085 owned '+stage+' runtime capsule and marker verified; no network source operation.')

def validate_evidence():
    from tools.E1085_context import validate_capture
    m=io.read(MANIFEST)
    for stage in ['network','decoder']:
        plan=io.read('data/metadata/E1085_'+stage+'_preflight_tool_arguments.json')
        chain=io.read(io.BASE+'/owned_contexts/'+stage+'_original_tool_chain.json')
        assert plan['sandbox_permissions']==('require_escalated'if stage=='network'else'use_default')
        validate_capture(chain,plan);g=io.guard('OP_E1085_'+stage+'_preflight_v1');r=io.read(io.BASE+'/owned_contexts/'+stage+'_result.json')
        assert r['creator_pid']==g['worker_pid']and r['stage']==stage and r['source_requests']==0 and r['runtime_files']==m[stage+'_runtime_files']and r['manifest_SHA256']==io.sha(MANIFEST)
    return True
