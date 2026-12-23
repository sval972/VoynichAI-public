from pathlib import Path
import sys,copy,gzip,hashlib,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1015_io as io
from tools.E1015_selector_A import select as A
from tools.E1015_selector_B import select as B
from tools.E1015_metadata_A import project as MA
from tools.E1015_metadata_B import project as MB
from tools.E1015_owned_inputs import bind,keys
from tools.E1015_driver import run
from tools.E1008_owned_inputs import rows
from tools.E1008_pairing_A import analyze
from tools.E1009_selector_A import select as old_select
from tools.E991_ledger_io import Writer
Q=io.BASE+'/qualification/v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);p,ledger=analyze(rows(keys()));pairs=[r for r in ledger if r['record_type']=='pair'];_,pilot=old_select(pairs);a=A(pairs,pilot);b=B(pairs,pilot);assert a==b and a[0]['primary'] is True and len(a[1])==52 and all(r['sample_position'] in [2,3] for r in a[1]);checks=['exact26x20_52disjoint']
 for name,source,expected in [('fewer_groups',keys(25),False),('extra_groups',keys(27),False),('fewer_samples',keys(26,19),False),('extra_samples',keys(26,21),False),('ambiguous_chosen',keys()+[keys()[2]],False),('unselected_earlier_alphabet',keys()+[('Earlier','owned','sample')],True)]:
  _,rs=analyze(rows(source));ps=[r for r in rs if r['record_type']=='pair'];_,old=old_select(ps);v=A(ps,old);assert v==B(ps,old) and v[0]['primary'] is expected,name
  if name=='unselected_earlier_alphabet':assert [r['key'] for r in v[1]]==[r['key'] for r in a[1]] and [r['pair_record_index'] for r in v[1]]!=[r['pair_record_index'] for r in a[1]]
  checks.append(name)
 overlap=copy.deepcopy(pilot);overlap[0]['image_index']=a[1][0]['image_index'];assert A(pairs,overlap)==B(pairs,overlap) and A(pairs,overlap)[0]['primary'] is False;checks.append('old_index_overlap_refused_no_replacement')
 duplicate=copy.deepcopy(pairs);chosen=[r['pair_record_index'] for r in a[1]];duplicate[chosen[1]]['image_indices']=duplicate[chosen[0]]['image_indices'][:];assert A(duplicate,pilot)==B(duplicate,pilot) and A(duplicate,pilot)[0]['primary'] is False;checks.append('duplicate_chosen_member_index')
 for name,source in [('case_alphabet',[('latin',g,s) for alphabet,g,s in keys()]),('Unicode_labels',[('Latin','é'+g if i//20%2 else 'é'+g,s) for i,(alphabet,g,s) in enumerate(keys())])]:
  _,rs=analyze(rows(source));ps=[r for r in rs if r['record_type']=='pair'];_,old=old_select(ps);v=A(ps,old);assert v==B(ps,old);assert v[0]['primary'] is (name=='Unicode_labels');checks.append(name)
 full=bind(Q+'/full26');fa=MA(full['problems']['A']);fb=MB(full['problems']['B']);assert fa==fb==a;checks.append('complete_frame_cert_oldpilot_to52_both_readers')
 small=bind(Q+'/small',groups=4,group_size=6);assert MA(small['problems']['A'])==MB(small['problems']['B']);checks.append('smaller_owned4x6')
 # New immutable corrupt input variants retain the old source and receipts.
 base=small['problems']['A'];raw=gzip.decompress(io.local(base['input']['path']).read_bytes());records=[__import__('json').loads(line) for line in raw.splitlines(keepends=True)]
 cases=[]
 for name,mutate in [('pair_order',lambda rs:rs.reverse()),('index_crossreference',lambda rs:next(r for r in rs if r['record_type']=='pair')['image_indices'].append(999)),('extra_schema',lambda rs:rs[0].update(owned_extra=True))]:
  rs=copy.deepcopy(records);mutate(rs);root=Q+'/'+name;io.local(root).mkdir();path=root+'/input.gz';rp=root+'/receipt.json';w=Writer(io.local(path),16*2**20)
  for r in rs:w.add(r)
  io.write(rp,w.receipt());d=copy.deepcopy(base);d['input']=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp));cases.append((name,d))
 for name,body,changes in [('truncated',io.local(base['input']['path']).read_bytes()[:-1],{}),('second_empty',io.local(base['input']['path']).read_bytes()+gzip.compress(b'',mtime=0),{}),('first_empty',gzip.compress(b'',mtime=0)+io.local(base['input']['path']).read_bytes(),{}),('count',io.local(base['input']['path']).read_bytes(),dict(rows=1)),('digest',io.local(base['input']['path']).read_bytes(),dict(decoded_SHA256='0'*64))]:
  root=Q+'/'+name;io.local(root).mkdir();path=root+'/input.gz';io.local(path).open('xb').write(body);r=io.read(base['input']['receipt']);r.update(compressed_bytes=len(body),compressed_SHA256=io.sha(path));r.update(changes);rp=root+'/receipt.json';io.write(rp,r);d=copy.deepcopy(base);d['input']=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp));cases.append((name,d))
 for name,problem in cases:
  for project in [MA,MB]:
   try:project(problem);raise RuntimeError('corrupt input accepted:'+name)
   except (AssertionError,ValueError,TypeError,KeyError,OSError,EOFError,zlib.error):pass
  checks.append('reject_'+name)
 process=[]
 for n,(role,fault) in enumerate([(None,None)]+[(r,f) for r in ['A','B'] for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','receipt_missing','receipt_mutation','input_mutation']]):
  root=Q+'/process/'+str(n);c=bind(root,groups=4,group_size=6);c['faults']={} if role is None else {role:fault};config=root+'/config.json';io.write(config,c);audit=run(config,root+'/run',True);io.write(root+'/audit.json',audit)
  if role is None:assert audit['prediction_pass'] is True and audit['complete_selection_ledgers_identical'] is True and audit['selection_digest_receipt_coherent'] is True
  else:assert audit['prediction_pass'] is None and audit['projection'] is None,(role,fault,audit['P0'])
  assert audit['all_owned_children_ended'];process.append(dict(role=role,fault=fault,pass_check=True))
 paths=['tools/E1015_io.py','tools/E1015_selector_A.py','tools/E1015_selector_B.py','tools/E1015_metadata_A.py','tools/E1015_metadata_B.py','tools/E1015_worker.py','tools/E1015_driver.py','tools/E1015_owned_inputs.py','tools/qualify_E1015.py']
 io.write('data/metadata/E1015_qualification.json',dict(utc=io.now(),status='PASS',scientific_checks=checks,process_cases=process,actual_new_cohort_selections=0,new_payload_opens=0,later_predictions_not_tested=True,bindings={p:io.sha(p) for p in paths}));print('E1015 owned metadata/role/coherence/process qualification PASS; no actual new selection or payload opening.')
if __name__=='__main__':main()
