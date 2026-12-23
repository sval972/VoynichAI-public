from pathlib import Path
import sys,os,subprocess,json,gzip
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1001_io as io
from tools.E991_ledger_io import equal_complete
def ledger_rows(v,length):
 path=io.local(v['ledger']);receipt=io.read(v['receipt'])
 if not equal_complete(path,path,receipt,receipt,2**20):raise ValueError('ledger receipt/bytes')
 with gzip.open(path,'rb')as f:raw=f.read(2**20+1)
 if len(raw)>2**20:raise ValueError('ledger cap')
 rows=[json.loads(line)for line in raw.splitlines()]
 if len(rows)!=v['complete_count_rows']or len(rows)>length+1:raise ValueError('complete rows')
 for i,row in enumerate(rows):
  if set(row)!={'depth','both','reference_only','alternative_only','neither','universe'}or any(type(n)is not int or n<0 for n in row.values())or row['depth']!=i or row['universe']!=17**i or sum(row[k]for k in ['both','reference_only','alternative_only','neither'])!=row['universe']:raise ValueError('partition row')
 if v['status']=='COMPLETE'and(len(rows)!=length+1 or v['answer']['final_counts']!=rows[-1]):raise ValueError('complete final count')
 if v['status']!='COMPLETE'and v['answer']is not None:raise ValueError('censor final must be null')
 return rows
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.permit();assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';started=io.now();timeout=False
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1001_worker.py'),role,config,dest],cwd=R,stdout=stdout,stderr=stderr)
   try:code=p.wait(timeout=.2 if owned and c.get('faults',{}).get(role)=='deadline'else 90)
   except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
  term=dict(parent_pid=os.getpid(),child_pid=p.pid,started_utc=started,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=True);tp=out+'/'+role+'_terminal.json';io.write(tp,term);success=not code and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=16384
  actors.append(dict(role=role,result=dest,terminal=tp,success=bool(success)))
  if success:
   v=io.read(dest);assert v['pid']==p.pid and v['parent_pid']==os.getpid()and v['role']==role;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';P1='COUNTING_UNASSESSED';projection=None;prediction=None;full_equal=common_equal=None;depths=[]
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR'
 else:
  try:
   rows=[ledger_rows(v,c['length'])for v in values];common=min(map(len,rows));common_equal=(rows[0][:common]==rows[1][:common])if common else None;depths=[len(x)-1 if x else None for x in rows]
   if common_equal is False:raise ValueError('common count disagreement')
   if all(v['status']=='COMPLETE'for v in values):
    full_equal=equal_complete(*[io.local(v['ledger'])for v in values],*[io.read(v['receipt'])for v in values],2**20)
    if not full_equal:raise ValueError('full ledger disagreement')
    final=rows[0][-1];ref=final['both']+final['reference_only'];alt=final['both']+final['alternative_only'];assert ref>0 and alt>0
    ratios=[]
    for denominator in [ref,alt]:
     f=Fraction(final['both'],denominator);ratios.append(dict(numerator=f.numerator,denominator=f.denominator))
    prediction=final['reference_only']>0 and final['alternative_only']>0;projection=dict(final_counts=final,intersection_over_reference=ratios[0],intersection_over_alternative=ratios[1],measure='UNIFORM_DISTINCT_LABEL_STRINGS_AT_FIXED_LENGTH_ONLY',not_natural_frequency_or_native_accuracy=True);P1='TWO_ONE_SIDED_SETS_AT_FIXED_LENGTH'if prediction else'ONE_SIDED_SET_ABSENT_AT_FIXED_LENGTH'
   elif any(v['status']=='CONTRACT_REFUSAL'for v in values):P1='FIXED_INPUT_OR_COUNT_CONTRACT_REFUSAL'
   else:P1='EXACT_LENGTH_COUNT_CENSORED'
  except(ValueError,OSError,EOFError,KeyError,TypeError):P0='NOT_READY_ACTOR_OR_LEDGER_DISAGREEMENT';P1='COUNTING_UNASSESSED';projection=prediction=None
 if not owned:io.verify()
 paths=[config]+[p.relative_to(R).as_posix()for p in io.local(out).iterdir()if p.is_file()];bindings={p:io.sha(p)for p in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=prediction,projection=projection,complete_count_ledger_bytes_identical=full_equal,common_completed_prefix_counts_identical=common_equal,last_completed_depths=depths,actor_statuses=[v['status']for v in values],censor_or_refusal_reasons=[v['censor_or_refusal']for v in values],actors=actors,bindings=bindings,all_owned_children_ended=True,no_new_key_native_or_observed_prediction_evidence=True)
if __name__=='__main__':
 a=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.write(io.BASE+'/independent_audit.json',a);print('E1001 actual fixed-length count controller ended; full agreement or explicit unknown.')
