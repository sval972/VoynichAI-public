from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1013_io as io
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and c==dict(inputs=io.read(io.SPEC)['inputs'])
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 load=import_module('tools.E1013_input_'+role).load;calculate=import_module('tools.E1013_model_'+role).calculate;ledger=dest[:-5]+'_ledger.jsonl';status='COMPLETE';projection=None;error=None
 try:
  points,images=load(c['inputs'][role]);result=calculate(points,images);rows=[dict(kind='cell',**r) for r in result['cells']]+[dict(kind='mean',**r) for r in result['means']];projection={k:result[k] for k in ['primary','secondary','optima']};projection.update(cell_count=len(result['cells']),mean_count=len(result['means']))
  with io.local(ledger).open('xb') as f:
   for row in rows:
    b=io.canonical(row)
    if f.tell()+len(b)>2*2**20:f.write(b[:2*2**20+1-f.tell()]);raise io.Unsupported('ledger_bytes')
    f.write(b)
  load(c['inputs'][role])
 except io.Unsupported as e:
  status='UNSUPPORTED';projection=None;error=str(e)
  if not io.local(ledger).exists():io.local(ledger).open('xb').write(io.canonical(dict(kind='unsupported',reason=str(e))))
 except (AssertionError,OSError,ValueError,TypeError,KeyError) as e:
  status='UNAVAILABLE';projection=None;error=type(e).__name__+':'+str(e)
  if not io.local(ledger).exists():io.local(ledger).open('xb').write(io.canonical(dict(kind='unavailable',reason=type(e).__name__)))
 if fault=='ledger_mutation':
  with io.local(ledger).open('ab') as f:f.write(b'owned')
 if fault=='ledger_truncation':
  with io.local(ledger).open('r+b') as f:f.truncate(max(0,io.local(ledger).stat().st_size-1))
 if fault=='disagreement' and projection is not None:projection['secondary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=ledger,bytes=io.local(ledger).stat().st_size,SHA256=io.sha(ledger)),private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
