from pathlib import Path
import sys,os,subprocess,json,hashlib,base64,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1010_process_tree import is_running
reg=read('data/metadata/E1010_tree_cleanup_preregistration.json');assert hashlib.sha256(Path(reg['cleanup_executable']).read_bytes()).hexdigest()==reg['cleanup_executable_SHA256'];root='results/E1010/v1/qualification/tree_guard';(R/root).mkdir(parents=True,exist_ok=False);cases=[]
for mode in ['normal','stop']:
 tag='OP_E1010_tree_probe_'+mode+'_v1';command=[sys.executable,'-B','-X','utf8','tools/run_with_storage_base_guard_v5_tree.py','tools/E1010_tree_guard_probe.py',tag]
 if mode=='stop':command.append('2')
 env=dict(os.environ);env.update(E1010_TREE_PROBE_MODE=mode,PYTHONDONTWRITEBYTECODE='1',TEMP=str(R/'tmp'),TMP=str(R/'tmp'),XDG_CACHE_HOME=str(R/'cache'));v=subprocess.run(command,cwd=R,env=env,capture_output=True,timeout=30,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));write(root+'/'+mode+'_tool_capture.json',dict(returncode=v.returncode,stdout_base64=base64.b64encode(v.stdout).decode(),stderr_base64=base64.b64encode(v.stderr).decode(),original_complete_bytes=True));g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');parent=read(root+'/'+mode+'_parent.json');child=read(root+'/'+mode+'_child.json');assert parent['pid']==g['worker_pid']==child['parent_pid']and child['pid']==parent['child_pid']
 pids=[parent['pid'],child['pid'],child['child_pid']]
 for _ in range(20):
  if not any(is_running(pid)for pid in pids):break
  time.sleep(.1)
 assert not any(is_running(pid)for pid in pids),'Owned probe tree must be ended'
 if mode=='normal':assert v.returncode==0 and g['worker_returncode']==0 and g['stop_reason']is None and all((R/root/(mode+'_'+role+'_completion.txt')).is_file()for role in ['parent','child'])
 else:
  assert v.returncode==1 and g['stop_reason']=='qualification_simulated_stop'and g['owned_tree_cleanup']['status']=='TREE_COMMAND_SUCCEEDED'and not any((R/root/(mode+'_'+role+'_completion.txt')).exists()for role in ['parent','child'])
 cases.append(dict(mode=mode,worker_pid=pids[0],child_pid=pids[1],leaf_pid=pids[2],all_measured_ended=True,guard_returncode=v.returncode,guard_path='logs/storage_resume_2026_10_03/'+tag+'_guard.json'))
paths=['tools/E1010_process_tree.py','tools/run_with_storage_base_guard_v5_tree.py','tools/E1010_tree_guard_probe.py','tools/E1010_tree_guard_probe_child.py','tools/prepare_E1010_tree_guard_OP.py','tools/qualify_E1010_tree_guard_OP.py','data/metadata/E1010_tree_cleanup_preregistration.json','data/metadata/E1010_tree_guard_preparation.json']
write('data/metadata/E1010_tree_cleanup_qualification.json',dict(utc=now(),status='PASS',cases=cases,cleanup_executable=reg['cleanup_executable'],cleanup_executable_SHA256=reg['cleanup_executable_SHA256'],bindings={p:sha(p)for p in paths},scope='Owned three-level process lifecycle, no actual pilot/source/holdout reads',original_guard_preserved=True));print('Owned normal and simulated-stop three-level trees measured ended; lifecycle qualification PASS.')
