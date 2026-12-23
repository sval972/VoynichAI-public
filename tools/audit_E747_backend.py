"""Independent payload and saved-result check; failed process exit is a gate."""
from pathlib import Path
from datetime import datetime,timezone
import sys,zipfile,csv,io,base64,hashlib,json,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ('preregistration','source_freeze','acquisition_code_freeze','inspection_code_freeze','inspection_code_freeze_v2','installation_freeze_v2','qualification_code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E747_'+name+'.json')['bindings'])
for tag in ('E747_EXACT_PACKAGE_ACQUISITION','E747_WHEEL_STATIC_INSPECTION_V2'):check_guard(tag)
first=load('logs/storage_resume_2026_10_03/E747_WHEEL_STATIC_INSPECTION_guard.json');assert first['worker_returncode']==1 and not first['storage_events'] and not first['stop_reason']
guard=load('logs/storage_resume_2026_10_03/E747_SOURCE_FREE_BACKEND_QUALIFICATION_guard.json');assert guard['worker_returncode']==3221226505 and not guard['storage_events'] and not guard['stop_reason']
reg=load('data/metadata/E747_preregistration.json');raw=Path('data/raw/external_methods/E747');wheel=raw/reg['wheel_name'];assert sha(wheel)==reg['wheel_sha256']
meta=load((raw/'pypi_metadata.json').as_posix());entry=next(u for u in meta['urls'] if u['filename']==reg['wheel_name']);assert entry['digests']['sha256']==sha(wheel) and entry['size']==wheel.stat().st_size and entry==load('results/E747/v1/selected_wheel_metadata.json')
receipts=[load('results/E747/v1/0'+str(i)+'_receipt.json') for i in (1,2)];assert all(r['GETs']==1 and not r['redirects'] and r['qualified'] and r['status']==200 and sha(r['raw_path'])==r['sha256'] for r in receipts)
site=Path('envs/E747_sat_site_v2');manifest=load('results/E747/v1/inspection_v2/wheel_manifest.json');byname={r['path']:r for r in manifest};assert len(byname)==len(manifest)==50
with zipfile.ZipFile(wheel) as z:
    assert set(z.namelist())==set(byname);bodies={n:z.read(n) for n in z.namelist()}
recordname=next(n for n in bodies if n.endswith('.dist-info/RECORD'));records=list(csv.reader(io.StringIO(bodies[recordname].decode('utf8'))));assert len(records)==50 and {r[0] for r in records}==set(bodies)
for name,digest,size in records:
    body=bodies[name];h=hashlib.sha256(body).hexdigest();assert byname[name]['sha256']==h and byname[name]['bytes']==len(body) and (site/name).read_bytes()==body
    if name==recordname:assert digest==size==''
    else:assert digest=='sha256='+base64.urlsafe_b64encode(hashlib.sha256(body).digest()).decode().rstrip('=') and int(size)==len(body)
    assert not Path(name).is_absolute() and ':' not in name and '\\' not in name and '..' not in Path(name).parts
amend=load('data/metadata/E747_inspection_v2_amendment.json');text=Path('tools/inspect_E747_backend.py').read_text(encoding='utf8')
for c in amend['replacements']:assert text.count(c['old'])==1;text=text.replace(c['old'],c['new'])
assert text==Path('tools/inspect_E747_backend_v2.py').read_text(encoding='utf8')
static=load('literature/raw/E747/v2/selected_API_sections.json');source=bodies['pysat/solvers.py'].decode('utf8').splitlines();assert len(static)==16
for s in static:assert s['text']=='\n'.join(source[s['start']-1:s['end']])
for name in ('WHEEL','METADATA','licenses/LICENSE.txt'):
    full='python_sat-1.9.dev5.dist-info/'+name;assert (Path('literature/raw/E747/v2')/full).read_bytes()==bodies[full]
origin=load('results/E747/v1/qualification/runtime_origins.json');assert origin['version']=='1.9.dev5'
for name,r in origin['modules'].items():
    assert sha(Path(r['path']))==r['sha256']
    if name!='six':assert Path(r['path']).resolve().is_relative_to(site.resolve())
cases=maps=keys=models=unknown=unverified_unsat=0
def answer_check(a,clauses,nvars):
    global models,unknown,unverified_unsat
    assert a['status'] in ('SAT','UNSAT_UNVERIFIED','UNKNOWN') and a['proof_independently_checked'] is False
    if a['status']=='SAT':
        model=a['model'];signed=a['signed_model'];assert len(model)==len(signed)==nvars and set(abs(l) for l in signed)==set(range(1,nvars+1))
        assert all(type(v) is bool for v in model) and all(model[abs(l)-1]==(l>0) for l in signed) and all(any(model[abs(l)-1]==(l>0) for l in c) for c in clauses);models+=1
    else:
        assert a['model'] is None and a['signed_model'] is None
        if a['status']=='UNKNOWN':unknown+=1
        else:unverified_unsat+=1
for label in 'ABCDEFGHI':
    source=readgz('results/E746/v1/'+label+'.jsonl.gz')[0];row=readgz('results/E747/v1/qualification/'+label+'.jsonl.gz')[0];assert row['input_sha256']==sha('results/E746/v1/'+label+'.jsonl.gz')
    enc=source['encoded'];blocks=[];found=[];answers=row['enumeration_answers'];assert len(answers)==len(row['accepted'])+1
    for j,a in enumerate(answers):
        answer_check(a,enc['clauses']+blocks,len(enc['variables']))
        if j==len(answers)-1:assert a['status']=='UNSAT_UNVERIFIED';break
        accepted=row['accepted'][j];k=accepted['mapping'];assert a['status']=='SAT' and k not in found
        assert all(a['model'][enc['key_variables'][c][v]-1] for c,v in enumerate(k)) and len(k)==len(set(k));node=0
        for pn,ordinal in accepted['path']:
            assert pn==node and a['model'][enc['edge_variables'][node][ordinal]-1];e=source['graph']['edges'][node][ordinal];assert all(k[c]==v for c,v in e['assignments']);node=e['to']
        assert node is None;found.append(k);blocks.append([-enc['key_variables'][c][v] for c,v in enumerate(k)])
    assert blocks==row['blocking_clauses'] and set(map(tuple,found))=={tuple(a['mapping']) for a in source['accepted']}
    assert len(row['all_full_map_queries'])==len(source['all_full_map_queries'])
    for q,old in zip(row['all_full_map_queries'],source['all_full_map_queries']):
        k=q['mapping'];assert k==old['mapping'];clauses=enc['clauses']+[[enc['key_variables'][j][v]] for j,v in enumerate(k)];answer_check(q['answer'],clauses,len(enc['variables']));assert q['answer']['status']==('SAT' if old['answer']['status']=='SAT' else 'UNSAT_UNVERIFIED');maps+=1
    cases+=1;keys+=len(found)
assert (cases,maps,keys)==(9,35,12)
probe=load('results/E747/v1/qualification/interrupt_probe.json');assert probe['after']=='UNSAT_UNVERIFIED' and probe['before'] in ('UNSAT_UNVERIFIED','UNKNOWN') and probe['P2']==('PASS' if probe['before']=='UNKNOWN' else 'PARTIAL_RESULT_BEFORE_INTERRUPT_NEEDED')
answer_check(probe['unit_after_clear'],[[1]],1)
assert load('results/E747/v1/qualification/scientific_tests.json')['all_complete'] and load('results/E747/v1/qualification/scientific_tests.json')['tests']==12
gate=dict(utc=datetime.now(timezone.utc).isoformat(),status='NOT_READY_RUNTIME_EXIT_FAILURE',P0='FAIL',P1='RETAINED_TINY_PAYLOADS_MATCH_FROZEN_EXACT_REFERENCE',P2=probe['P2'],worker_returncode=guard['worker_returncode'],hex_returncode=hex(guard['worker_returncode']),output_summary_does_not_override_failed_process=True,crash_phase='AFTER_FINAL_SUMMARY_PRINT_BEFORE_SUCCESSFUL_PROCESS_EXIT',root_cause_unknown=True,storage_events=[],natural_runs_authorized=False)
dump(Path('results/E747/v1/qualification_gate.json'),gate)
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,retained_payload_checks_pass=True,backend_ready=False,P0='FAIL_RUNTIME_EXIT',P1='TINY_REFERENCE_PAYLOAD_MATCH_ONLY',P2=probe['P2'],wheel_bytes=wheel.stat().st_size,payload_files=50,payload_bytes=sum(map(len,bodies.values())),record_hashes_checked=49,metadata_files_full_read=3,selected_API_methods=16,sourcefree_cases=cases,full_map_queries=maps,accepted_keys=keys,sat_models_checked=models,unverified_unsat_statuses=unverified_unsat,unknown_statuses=unknown,proofs_saved_not_verified=True,producer_or_backend_helpers_imported=False,no_native_or_natural_run=True)
p=Path('results/E747/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out);print(gate)
