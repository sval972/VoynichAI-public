from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1011_common_v2 as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c=={'inputs':io.read(io.SPEC)['inputs']}
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   args=[sys.executable,'-B','-X','utf8',str(R/'tools/E1011_worker_v2.py'),role,config,dest]+(['OWNED'] if owned else [])
   child=subprocess.Popen(args,cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if owned and c.get('faults',{}).get(role)=='deadline' else 20)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  terminal=out+'/'+role+'_terminal.json';io.write(terminal,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=32768
  actors.append(dict(role=role,result=dest,terminal=terminal,success=ok))
  if ok:
   value=io.read(dest);assert value['role']==role and value['pid']==child.pid and value['parent_pid']==os.getpid();values.append(value)
  if owned and c.get('faults',{}).get(role)=='file_missing':io.local(out+'/'+role+'_ledger.jsonl').unlink()
  if owned and c.get('faults',{}).get(role)=='file_mutation':
   with io.local(out+'/'+role+'_ledger.jsonl').open('ab') as f:f.write(b'owned')
  if owned and c.get('faults',{}).get(role)=='input_mutation':
   with io.local(c['inputs'][role][0]['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT'
 elif values[0]['status']!='COMPLETE':P1='NOT_READY_INPUT_OR_OUTPUT_CONTRACT'
 else:
  try:
   full=[]
   for v in values:
    e=v['ledger'];p=io.local(e['path']);assert p.is_relative_to(io.local(out)) and p.stat().st_size==e['bytes']<=4*2**20 and io.sha(e['path'])==e['SHA256'];raw=p.read_bytes();assert raw.endswith(b'\n');rows=[json.loads(line) for line in raw.splitlines(keepends=True)];assert len(rows)==8 and b''.join(io.canonical(row) for row in rows)==raw
    for ordinal,(row,source) in enumerate(zip(rows,c['inputs'][v['role']])):
     assert row['ordinal']==ordinal==source['ordinal'] and row['source_SHA256']==source['SHA256'] and row['source_bytes']==source['bytes'] and io.sha(source['path'])==source['SHA256'] and io.local(source['path']).stat().st_size==source['bytes'];parsed=row['parse']
     assert dict(ordinal=ordinal,grammar=parsed['grammar'],summary=parsed['summary'],error=parsed['error'])==v['projection']['documents'][ordinal]
     if parsed['grammar'] is True:
      original=io.local(source['path']).read_bytes();assert b''.join(bytes.fromhex(line['raw_hex']) for line in parsed['lines'])==original and parsed['complete_accounting'] is True and parsed['summary']['bytes']==len(original)
    primary=None if any(r['parse']['grammar'] is None for r in rows) else all(r['parse']['grammar'] for r in rows);assert primary==v['projection']['primary'];secondary=None if primary is not True else all(r['parse']['summary']['field3_nonnegative'] and r['parse']['summary']['field3_nondecreasing'] and r['parse']['summary']['distinct_positive_within_block_gaps']>=2 for r in rows);assert secondary==v['projection']['secondary'];full.append(raw)
   assert full[0]==full[1];equal=True;projection=values[0]['projection'];P1='EXACT_SYMBOLIC_FORMAT_READY_ONLY' if projection['primary'] is True else 'MEASURED_GRAMMAR_FAILURE' if projection['primary'] is False else 'NOT_READY_SYMBOLIC_BOUND'
  except (AssertionError,OSError,ValueError,KeyError,TypeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[e['path'] for entries in c['inputs'].values() for e in entries]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if projection is None else projection['secondary'],projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_raw_source_human_view=True,no_pixel_physical_or_native_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1011 exact symbolic audit ended; no source rows displayed.')
