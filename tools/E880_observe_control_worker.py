from pathlib import Path
import sys,os,json
R=Path(__file__).resolve().parents[1];folder,out=sys.argv[1:];destination=(R/folder).resolve();assert destination.is_relative_to(R/'results/E880/v1/qualification') and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;prefix=destination/'control_source_cache';assert not prefix.exists();prefix.mkdir();sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
import subprocess
from tools import E880_io as io
from tools.E880_policy import Policy
from tools.E880_observe_reference import verify_observations
from tools.E880_observe import DEFAULT
policy=Policy(R,[destination],read_roots=[R/'tools',destination]);start=io.now();policy.install();blocked=[];marker=destination/'MUST_NOT_EXIST'
def command():
 child=subprocess.Popen([sys.executable,'-B','-c',"import sys;open(sys.argv[1],'xb').write(b'SYNTHETIC_MUST_NOT_RUN');raise SystemExit(97)",str(marker)],cwd=str(destination),stdout=subprocess.PIPE,stderr=subprocess.PIPE);child.communicate(timeout=5)
for name,fn in [('Popen',command),('system',lambda:os.system('exit 97'))]:
 try:fn()
 except PermissionError:blocked.append(name)
 else:raise AssertionError('process request not blocked')
assert not marker.exists() and blocked==['Popen','system'] and len(policy.denied)==len(policy.process_observations)==2
value=dict(execution_start_utc=start,stage_ledger=[],denied_audit_attempts=policy.denied,process_observations=policy.process_observations,process_observation_overflow_count=0);reg=dict(DEFAULT,primary_imports=[]);result=verify_observations(value,reg,os.getpid(),io.now());assert result['valid'] and result['complete_safe_requests']==2
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),value=value,verification=result,actual_api_requests_blocked_before_child_or_shell_creation=True,not_a_full_native_OS_child_attestation=True,no_target_imports=True));print(json.dumps(dict(status='PASS',blocked=blocked)))
