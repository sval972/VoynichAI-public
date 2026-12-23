"""No caller-supplied script, guard tag or runtime; exclusive checked dispatch."""
from pathlib import Path
import sys,os,subprocess,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import decode
from tools.E896_common import now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
 with p.open('x',encoding='utf8')as f:json.dump(v,f,ensure_ascii=True,indent=2,allow_nan=False);f.write('\n')
def dispatch(manifest,phase,root=R,owned=False):
 root=Path(root).resolve()
 if owned:
  if not root.is_relative_to(R/'results/OP007/v1/qualification/owned'):raise ValueError('owned root')
 else:
  if root!=R:raise ValueError('actual root')
 path=root/manifest
 if not path.resolve().is_relative_to(root):raise ValueError('manifest path escape')
 m=decode(path.read_bytes());p=A(m,phase,root);q=B(m,phase,root)
 if p!=q:raise ValueError('validator disagreement')
 if manifest!='data/metadata/'+p['scope']+'_stage_manifest.json'or(owned and p['scope']!='E9000'):raise ValueError('manifest identity')
 before=sha(path);folder=root/'logs/stage_dispatch'/p['guard_tag'];folder.mkdir(parents=True,exist_ok=False)
 intent=dict(utc=now(),manifest_path=manifest,manifest_SHA256=before,plan=p,owned_fixture=owned,source_or_scientific_truth_not_qualified=True)
 write(folder/'intent.json',intent)
 env=dict(os.environ);env['PYTHONDONTWRITEBYTECODE']='1';env['TEMP']=str(root/'tmp');env['TMP']=env['TEMP'];env.pop('PYTHONPYCACHEPREFIX',None)
 (root/'tmp').mkdir(exist_ok=True)
 run=subprocess.run(p['command'],cwd=root,env=env,capture_output=True)
 for label,data in [('stdout',run.stdout),('stderr',run.stderr)]:
  (folder/(label+'.bin')).open('xb').write(data)
 gp=root/'logs/storage_resume_2026_10_03'/(p['guard_tag']+'_guard.json');status='PARTIAL_GUARD_RECEIPT_MISSING';guard=None;clean=False
 if gp.is_file():
  try:
   guard=decode(gp.read_bytes());clean=type(guard)is dict and guard['script']==p['script']and type(guard['worker_returncode'])is int and guard['worker_returncode']==0 and not guard['stop_reason']and guard['storage_events']==[]
   status='PASS_CHECKED_STAGE'if run.returncode==0 and clean else'FAILED_CHECKED_STAGE'
  except (ValueError,UnicodeError,KeyError,TypeError):status='PARTIAL_GUARD_RECEIPT_INVALID'
 unchanged=sha(path)==before and sha(root/p['script'])==p['script_sha256']and sha(root/'tools/run_with_storage_base_guard_v4.py')==p['guard_sha256']
 if not unchanged:status='PARTIAL_BOUND_BYTES_CHANGED'
 receipt=dict(utc=now(),status=status,guard_process_returncode=run.returncode,bound_bytes_unchanged=unchanged,intent_SHA256=sha(folder/'intent.json'),manifest_SHA256=before,guard_receipt_path=gp.relative_to(root).as_posix()if gp.exists()else None,guard_receipt_SHA256=sha(gp)if gp.exists()else None,raw_outputs={k:dict(path=(folder/(k+'.bin')).relative_to(root).as_posix(),bytes=(folder/(k+'.bin')).stat().st_size,SHA256=sha(folder/(k+'.bin')))for k in ['stdout','stderr']},owned_fixture=owned,no_new_general_worker_deadline=True)
 write(folder/'return.json',receipt);print(json.dumps(dict(scope=p['scope'],phase=phase,guard_tag=p['guard_tag'],status=status,raw_outputs_not_displayed=True)))
 return 0 if status=='PASS_CHECKED_STAGE'else 1
if __name__=='__main__':
 args=sys.argv[1:]
 if len(args)==4 and args[0]=='--owned-root':raise SystemExit(dispatch(args[2],args[3],args[1],owned=True))
 if len(args)!=2:raise ValueError('manifest and phase required')
 raise SystemExit(dispatch(args[0],args[1]))
