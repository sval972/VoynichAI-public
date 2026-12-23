from pathlib import Path
import sys,copy,json,gzip
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP011_io as io
from tools.OP011_hash_driver import gather
from tools.OP011_hash_analysis import analyse
io.guard('OP_OP011_hash_qualification_v1');q=io.read('data/metadata/OP011_hash_qualification.json');assert q['status']=='PASS'
for p,h in q['bindings'].items():assert io.sha(p)==h
root=io.BASE+'/qualification/analysis_v1';io.local(root).mkdir(exist_ok=False);base=io.BASE+'/qualification/hash_v1/vectors';plan=io.read(base+'/plan.json');A=gather(base+'/A_normal.jsonl_request.json',io.read(base+'/A_normal.jsonl_process_terminal.json'),plan);B=gather(base+'/B_normal.jsonl_request.json',io.read(base+'/B_normal.jsonl_process_terminal.json'),plan);claims=[dict(manifest='OWNED',manifest_SHA256='f'*64,field='hashes',path=j['path'],expected_SHA256=j['expected_SHA256s'][0])for j in plan['jobs']];cases=[]
a=analyse(plan,A,B,iter(claims),root+'/all_match.jsonl.gz',0,True);assert a['source_claim_preservation_complete']and a['claim_comparisons']==dict(MATCH=3,MISMATCH=0,UNASSESSED=0);cases.append('all_full_readers_and_claims_match')
wrong=copy.deepcopy(claims);wrong[0]['expected_SHA256']='0'*64;a=analyse(plan,A,B,iter(wrong),root+'/mismatch.jsonl.gz',0,True);assert a['all_recognized_claims_match_current_stable_sources']is False and a['claim_comparisons']['MISMATCH']==1 and not a['source_claim_preservation_complete'];cases.append('mismatch_not_repaired')
duplicate=claims+[dict(claims[0],field='frozen_input_hash_checks',expected_SHA256='0'*64)];a=analyse(plan,A,B,iter(duplicate),root+'/conflict.jsonl.gz',0,True);assert a['recognized_claims']==4 and a['claim_comparisons']==dict(MATCH=3,MISMATCH=1,UNASSESSED=0);cases.append('every_conflicting_claim_retained')
bad=copy.deepcopy(B);bad[0]['SHA256']='0'*64;a=analyse(plan,A,bad,iter(claims),root+'/reader_disagreement.jsonl.gz',0,True);assert a['agreement_on_ready_source_hashes']is False and a['claim_comparisons']['UNASSESSED']==1 and a['paths'][0]['current_agreed_SHA256']is None;cases.append('no_preferred_reader_on_disagreement')
missing=copy.deepcopy(B);missing.pop(0);a=analyse(plan,A,missing,iter(claims),root+'/missing.jsonl.gz',0,True);assert a['agreement_on_ready_source_hashes']is None and not a['all_jobs_have_terminal_records']and a['claim_comparisons']['UNASSESSED']==1;cases.append('missing_is_unassessed_not_mismatch')
changed=copy.deepcopy(plan);changed['jobs'][0]['mtime_100ns']+=1;a=analyse(changed,A,B,iter(claims),root+'/late_metadata_change.jsonl.gz',0,True);assert a['claim_comparisons']['UNASSESSED']==1 and a['paths'][0]['read_agreed_SHA256']is not None and a['paths'][0]['current_agreed_SHA256']is None;cases.append('late_metadata_change_preserves_read_digest_but_not_current_claim')
a=analyse(plan,A,B,iter(claims),root+'/selection_issue.jsonl.gz',1,True);assert not a['source_claim_preservation_complete']and a['all_recognized_claims_match_current_stable_sources']is True;cases.append('selection_issue_distinct_from_valid_claim_matches')
with gzip.open(io.local(root+'/conflict.jsonl.gz'),'rb')as f:rows=[json.loads(line)for line in f]
assert len(rows)==4 and [r['claim_ordinal']for r in rows]==list(range(4))and rows[-1]['match']is False
pins=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP011*')if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(root).rglob('*')if p.is_file()]+['data/metadata/OP011_hash_qualification.json']
io.write('data/metadata/OP011_analysis_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,bindings={p:io.sha(p)for p in sorted(set(pins))},retained_raw_source_hashes_started=0,source_content_decodes=0));print('OP011 full witness/claim comparison and uncertainty qualification PASS; retained source hashes not started.')
