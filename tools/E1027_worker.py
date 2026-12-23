from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1027_io as io
def summarize(rows,config):
 expected=io.cases(config);assert len(rows)==len(expected) and [r['source'] for r in rows]==expected
 supported=sum(r['mapped']['status']=='SUPPORTED' for r in rows);unsupported=len(rows)-supported
 keys=['invariance','reflection','swap','order','bounds','collapsed_center'];valid=all(all(type(r['checks'][k])is bool and r['checks'][k] for k in keys) for r in rows)
 stability=all(r['checks']['stability'] is True for r in rows if r['mapped']['status']=='SUPPORTED')
 return dict(primary=valid,secondary=stability,cases=len(rows),supported=supported,unsupported=unsupported,all_transform_domain_checks=valid,all_stability_bounds=stability,source_reads=0,model_scores_computed=0)

def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==io.config()
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 calculate=import_module('tools.E1027_'+role).calculate;path=dest[:-5]+'_ledger.jsonl';rows=[];status='COMPLETE';projection=None;error=None
 try:
  cases=io.cases(c);assert 1<=len(cases)<=729
  with io.local(path).open('xb') as f:
   for case in cases:
    row=calculate(case);b=io.canonical(row);assert f.tell()+len(b)<=4*2**20;f.write(b);rows.append(row)
  projection=summarize(rows,c)
 except (AssertionError,OSError,ValueError,TypeError,KeyError,ZeroDivisionError) as e:status='CONTRACT_REFUSAL';error=type(e).__name__
 if not io.local(path).exists():io.local(path).open('xb').write(io.canonical(dict(contract_refusal=True)))
 if fault=='disagreement' and projection is not None:projection['primary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=path,bytes=io.local(path).stat().st_size,SHA256=io.sha(path)),private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
