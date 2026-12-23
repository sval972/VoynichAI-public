from pathlib import Path
import sys,os,json,hashlib,copy,ctypes
from ctypes import wintypes
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP011_io as io
from tools.OP011_preflight import jobs
from tools.OP011_hash_driver import request,launch,finish,gather,compare,PS
from tools.OP011_hash_frames import prefix_descriptor
root=io.BASE+'/qualification/hash_v1';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
EMPTY='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855';ABC='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
def plan(name,values):
 folder=root+'/'+name;io.local(folder).mkdir(exist_ok=False);groups={};states={}
 for index,(filename,data,expected)in enumerate(values):
  p=folder+'/'+filename;io.local(p).open('xb').write(data);os.utime(io.local(p),ns=(1700000000123456700,1700000000123456700));st=io.local(p).stat();literal='data/raw/OWNED_'+name+'_'+str(index);groups[literal]=dict(count=1,hashes={expected});states[literal]=dict(state='READY',real_path=io.local(p).as_posix(),size=st.st_size,mtime_100ns=st.st_mtime_ns//100,error_class=None)
 rows,total=jobs(groups,lambda p:states[p]);path=folder+'/plan.json';io.write(path,dict(root=R.as_posix(),jobs=rows,source_bytes_to_hash_per_engine=total,plan_role='OWNED_ONLY'));return folder,path,io.read(path)
def pair(folder,path,plan,tag,prior=None,fault=None,timeout=10):
 req={role:request(path,folder+'/'+role+'_'+tag+'.jsonl',role,True,prior=None if prior is None else prior[role],fault=fault)for role in ['A','B']};handles={role:launch(req[role],timeout)for role in ['A','B']};terms={role:finish(handles[role])for role in ['A','B']};return req,terms
def expect_failure(fn):
 try:fn()
 except (AssertionError,ValueError,FileNotFoundError):return
 raise AssertionError('owned failure not rejected')
data=bytes(range(256))*4097;binary=hashlib.sha256(data).hexdigest();folder,path,p=plan('vectors',[('empty.bin',b'',EMPTY),('abc.bin',b'abc',ABC),('space $ ` é.bin',data,binary)])
req,t=pair(folder,path,p,'normal');rows={role:gather(req[role],t[role],p)for role in ['A','B']};a=compare(p,rows['A'],rows['B']);assert a['agreement_on_ready_source_hashes']is True and a['agreed_current_paths']==3
assert [rows['A'][j]['SHA256']for j in range(3)]==[EMPTY,ABC,binary]and [rows['B'][j]['SHA256']for j in range(3)]==[EMPTY,ABC,binary];cases.append('known_empty_abc_full_binary_UTF8_special_path_and_100ns_mtime')
# A consistent pin mismatch is observed, never repaired or selected away.
f,pp,p2=plan('wrongpin',[('current.bin',b'abx',ABC)]);rr,tt=pair(f,pp,p2,'normal');vv={role:gather(rr[role],tt[role],p2)for role in ['A','B']};c=compare(p2,vv['A'],vv['B']);assert c['agreement_on_ready_source_hashes']is True and c['paths'][0]['current_agreed_SHA256']!=ABC and io.local(f+'/current.bin').read_bytes()==b'abx';cases.append('wrong_historical_pin_not_repaired')
# Planned-ready deletion and a same-size write after planning remain unassessed.
for name,change,want in [('deleted','delete','MISSING_AT_HASH'),('changed','change','CHANGED_SINCE_PREFLIGHT')]:
 f,pp,p2=plan(name,[('source.bin',b'abc',ABC)]);source=io.local(f+'/source.bin');io.local(f+'/original_copy.bin').open('xb').write(source.read_bytes())
 if change=='delete':source.unlink()
 else:source.write_bytes(b'abx')
 rr,tt=pair(f,pp,p2,'normal');vv={role:gather(rr[role],tt[role],p2)for role in ['A','B']};assert all(vv[role][0]['status']==want and vv[role][0]['SHA256']is None for role in vv)and compare(p2,vv['A'],vv['B'])['agreement_on_ready_source_hashes']is None;cases.append(name)
# A literal planned nonready job is not a fallback raw read.
for state in ['MISSING','NOT_REGULAR','UNSAFE','STAT_ERROR']:
 f,pp,p2=plan('nonready_'+state,[('source.bin',b'abc',ABC)]);p2['jobs'][0]['state']=state;new=f+'/nonready_plan.json';io.write(new,p2);rr,tt=pair(f,new,p2,'normal');vv={role:gather(rr[role],tt[role],p2)for role in ['A','B']};assert all(vv[role][0]['status']=='SKIPPED_PLAN_'+state and vv[role][0]['bytes_read']==0 for role in vv);cases.append('plan_'+state)
# Both implementations must reject a source outside the owned input boundary.
f,pp,p2=plan('unsafe_target',[('source.bin',b'abc',ABC)]);p2['jobs'][0]['real_path']=str(R/'data/raw/NOT_OPENED_BY_OWNED_TEST');new=f+'/unsafe_plan.json';io.write(new,p2);rr,tt=pair(f,new,p2,'normal');vv={role:gather(rr[role],tt[role],p2)for role in ['A','B']};assert all(vv[role][0]['status']=='UNSAFE'and vv[role][0]['bytes_read']==0 for role in vv);cases.append('unsafe_source_not_opened')
# Exclusive Windows read handle gives a real read error without ACL changes.
f,pp,p2=plan('locked',[('source.bin',b'abc',ABC)]);kernel=ctypes.WinDLL('kernel32',use_last_error=True);kernel.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,wintypes.LPVOID,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];kernel.CreateFileW.restype=wintypes.HANDLE;kernel.CloseHandle.argtypes=[wintypes.HANDLE];handle=kernel.CreateFileW(str(io.local(f+'/source.bin')),0x80000000,0,None,3,0x80,None);assert handle not in [None,ctypes.c_void_p(-1).value]
try:
 rr,tt=pair(f,pp,p2,'normal');vv={role:gather(rr[role],tt[role],p2)for role in ['A','B']};assert all(vv[role][0]['status']=='ERROR'and vv[role][0]['SHA256']is None for role in vv)
finally:assert kernel.CloseHandle(handle)
cases.append('real_locked_read_error_no_ACL_change')
# Durable first-job checkpoint and pending-only resume for each actual reader.
f,pp,p2=plan('resume',[('first.bin',b'abc',ABC),('second.bin',b'',EMPTY)]);rr,tt=pair(f,pp,p2,'attempt0',fault='stop_after_one');prior={}
for role in ['A','B']:
 assert tt[role]['returncode']==75 and tt[role]['child_ended'];v=gather(rr[role],tt[role],p2,False);assert set(v)=={0};prior[role]=[tt[role]['output_descriptor']]
rr2,tt2=pair(f,pp,p2,'attempt1',prior=prior);vv={role:gather(rr2[role],tt2[role],p2)for role in ['A','B']};assert compare(p2,vv['A'],vv['B'])['agreement_on_ready_source_hashes']is True
for role in ['A','B']:
 raw=io.local(io.read(rr2[role])['output']).read_bytes();assert len(raw.splitlines())==1 and json.loads(raw)['job_id']==1 and io.sha(prior[role][0]['path'])==prior[role][0]['SHA256']
cases.append('checkpoint_complete_prefix_pending_only_resume')
# Retained uncommitted tail is not a complete hash record and is never repaired.
partial_prior={}
for role in ['A','B']:
 source=io.local(prior[role][0]['path']);new=f+'/'+role+'_with_uncommitted_tail.jsonl';io.local(new).open('xb').write(source.read_bytes()+b'{"incomplete":');partial_prior[role]=[prefix_descriptor(new)];assert partial_prior[role][0]['uncommitted_tail_bytes']>0
rr3,tt3=pair(f,pp,p2,'attempt2',prior=partial_prior);vv={role:gather(rr3[role],tt3[role],p2)for role in ['A','B']};assert compare(p2,vv['A'],vv['B'])['agreement_on_ready_source_hashes']is True;cases.append('uncommitted_tail_retained_not_counted')
for fault in ['failure','missing','deadline']:
 f,pp,p2=plan('process_'+fault,[('source.bin',b'abc',ABC)]);rr,tt=pair(f,pp,p2,'fault',fault=fault,timeout=.1 if fault=='deadline'else 10)
 for role in ['A','B']:expect_failure(lambda role=role:gather(rr[role],tt[role],p2));assert tt[role]['child_ended']
 cases.append('both_position_'+fault)
# Post-terminal alteration cannot become a trusted result.
for role in ['A','B']:
 term=copy.deepcopy(t[role]);out=io.read(req[role])['output'];original=io.local(out).read_bytes();corrupt=folder+'/'+role+'_altered.jsonl';io.local(corrupt).open('xb').write(original+b'OWNED');term['output_descriptor']=dict(term['output_descriptor'],path=corrupt);expect_failure(lambda role=role,term=term:gather(req[role],term,p));cases.append(role+'_altered_output_refused')
for role in ['A','B']:
 bad_prior=copy.deepcopy(prior);bad_prior[role][0]['SHA256']='0'*64;out=f+'/'+role+'_badprior.jsonl';r=request(pp,out,role,True,prior=bad_prior[role]);th=finish(launch(r,10));assert th['returncode']!=0 and th['child_ended'];cases.append(role+'_altered_prior_identity_refused')
# Preserve selected actual .NET assemblies and Python modules from normal workers.
runtime=set()
for role in ['A','B']:
 r=io.read(req[role]);d=io.read(r['output']+'.runtime.json');runtime.update(d['module_files']if role=='A'else d['assemblies'])
runtime.add(PS);runtime.add(sys.executable)
files=[dict(path=Path(p).as_posix(),sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)if Path(p).is_file()]
io.write('data/metadata/OP011_hash_selected_runtime.json',dict(utc=io.now(),files=files,selected_not_full_OS_or_native_loader=True,Python_hash_backend=io.read(io.read(req['A'])['output']+'.runtime.json')['hash_backend_module'],PowerShell_version=io.read(io.read(req['B'])['output']+'.runtime.json')['powershell_version']))
pins=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP011*')if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(root).rglob('*')if p.is_file()]+['data/metadata/OP011_hash_selected_runtime.json']
io.write('data/metadata/OP011_hash_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,bindings={p:io.sha(p)for p in sorted(set(pins))},existing_retained_raw_hashes_started=0,existing_source_decodes=0,owned_bytes_only=True));print('OP011 actual Python/.NET owned hash/error/checkpoint/provenance qualification PASS; retained raw sources not hashed.')
