from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP011_io as io
from tools.OP011_hash_lifecycle import complete_prefix
from tools.OP011_hash_driver import request,launch,finish,gather
from tools.OP011_hash_frames import prefix_descriptor
io.guard('OP_OP011_hash_qualification_v1');root=io.BASE+'/qualification/checkpoint_v1';io.local(root).mkdir(exist_ok=False);base=io.BASE+'/qualification/hash_v1/resume';plan_path=base+'/plan.json';plan=io.read(plan_path);cases=[]
def refused(f):
 try:f()
 except (AssertionError,ValueError,FileNotFoundError):return
 raise AssertionError('invalid prefix accepted')
for role in ['A','B']:
 req=base+'/'+role+'_attempt0.jsonl_request.json';t=io.read(base+'/'+role+'_attempt0.jsonl_process_terminal.json');rows=complete_prefix(req,t,plan);assert set(rows)=={0};cases.append(role+'_durable_nonzero_exit_prefix')
 # A stop reason does not fabricate a record; complete bytes are checked independently.
 simulated=dict(t,timeout=True,returncode=-1);assert complete_prefix(req,simulated,plan)==rows;cases.append(role+'_synthetic_stop_reason_same_exact_prefix')
 tail=base+'/'+role+'_with_uncommitted_tail.jsonl';descriptor=prefix_descriptor(tail);adapted=dict(t,output_descriptor=descriptor);assert complete_prefix(req,adapted,plan)==rows and descriptor['uncommitted_tail_bytes']>0;cases.append(role+'_uncommitted_tail_preserved')
 bad=copy.deepcopy(t);bad['output_descriptor']['SHA256']='0'*64;refused(lambda:complete_prefix(req,bad,plan));bad=copy.deepcopy(t);bad['child_pid']+=1;refused(lambda:complete_prefix(req,bad,plan));cases.append(role+'_forged_hash_or_PID_rejected')
 # A successful zero-new-job completion can finish a fully durable old prefix.
 vector=io.BASE+'/qualification/hash_v1/vectors';vp=io.read(vector+'/plan.json');old=io.read(vector+'/'+role+'_normal.jsonl_process_terminal.json')['output_descriptor'];new=request(vector+'/plan.json',root+'/'+role+'_all_skipped.jsonl',role,True,prior=[old]);term=finish(launch(new,10));r=gather(new,term,vp);assert len(r)==3 and io.local(io.read(new)['output']).stat().st_size==0;cases.append(role+'_all_jobs_skipped_metadata_completion')
pins=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP011*')if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(root).rglob('*')if p.is_file()]
io.write('data/metadata/OP011_checkpoint_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,bindings={p:io.sha(p)for p in sorted(set(pins))},synthetic_stop_reason_tests_labeled_not_actual_source_events=True,retained_raw_source_hashes_started=0));print('OP011 pending-prefix/provenance/zero-new-job completion qualification PASS; existing raw hashes0.')
