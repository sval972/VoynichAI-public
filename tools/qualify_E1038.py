from pathlib import Path
import sys,itertools,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1038_io as io
from tools.E1038_router_A import route as A
from tools.E1038_router_B import route as B
from tools.E1038_owned import bind,TRAIN,TEST
from tools.E1038_driver import run
from tools.E1038_lifecycle import runtime,render,exact_return
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);limits=io.read(io.SPEC);checks=[]
 for name,raw in [('baseline',TRAIN+TEST),('comments',b'// private\n'+TRAIN+b'// following test label\n'+TEST+b'\n'),('CRLF',(TRAIN+TEST).replace(b'\n',b'\r\n')),('unterminated',(TRAIN+TEST).rstrip(b'\n')),('CR_body',TRAIN+TEST+b'opaque\rbody'),('header_spaces',b' \tWORD\tA \ttrn_UJI_W01-01\t \nbody\n'+TEST),('test_poison',TRAIN+b'WORD \xff tst_UPV_W02-01\n\xff\0\xfe\n')]:
  a=A(raw,limits);assert a==B(raw,limits);assert b'following test label'not in a[2]and b'\xff'not in a[2]and b'\xfe'not in a[2];checks.append('byte_contract_'+name)
 for raw in [b'WORD A trn_UJI_W00-01\n',b'WORD A trn_UJI_W61-01\n',b'WORD A trn_UJI_W01-03\n',b'WORD A trn_OTHER_W01-01\n',b'WORD A trn_UJI_W01-01 extra\n',b'WORD A\n',b'WORD '+b'x'*17+b' trn_UJI_W01-01\n',b'\xff unassigned\n']:
  for fn in [A,B]:
   try:fn(raw,limits);raise RuntimeError('bad directive accepted')
   except ValueError:pass
 checks.append('malformed_headers_and_unassigned_bytes_refused')
 for raw,update in [(bytearray(TRAIN),{}),(TRAIN,dict(source_cap=len(TRAIN)-1)),(TRAIN,dict(line_cap=1)),(TRAIN,dict(line_byte_cap=8))]:
  for fn in [A,B]:
   try:fn(raw,dict(limits,**update));raise RuntimeError('type or whole cap accepted')
   except ValueError:pass
 checks.append('strict_bytes_and_whole_caps_no_prefix')
 alphabet=[b'WORD A trn_UJI_W01-01\n',b'WORD \xff tst_UPV_W02-01\n',b'\xff\0body\n',b'// opaque comment\n',b'\n',b'WORDX\n'];digest=hashlib.sha256();cases=refused=0
 for n in range(6):
  for choices in itertools.product(range(len(alphabet)),repeat=n):
   raw=b''.join(alphabet[i]for i in choices);results=[]
   for fn in [A,B]:
    try:m,rows,selected=fn(raw,limits);v=dict(status='COMPLETE',metadata=m,ledger=rows,selected_hex=selected.hex())
    except ValueError:v=dict(status='REFUSED')
    results.append(v)
   assert results[0]==results[1];digest.update(io.canonical(dict(ordinal=cases,choices=list(choices),result=results[0])));cases+=1;refused+=results[0]['status']=='REFUSED'
 assert cases==9331;checks.append('9331_owned_complete_comparisons_not_aggregate_only')
 test_header=b'WORD \xff tst_UPV_W02-01\n';train_header2=b'WORD B trn_UJI_W01-02\n';end=train_header2+b'FIXED TRAIN TWO\n';expected=TRAIN+end;variants=[b'\xff\0new\n',b'// test label secret\n',b'\n',b'WORDX\n',b'opaque\r\xff\n'];noninterference=0
 for n in range(4):
  for parts in itertools.product(variants,repeat=n):
   raw=TRAIN+test_header+b''.join(parts)+end;a=A(raw,limits);assert a==B(raw,limits)and a[2]==expected;noninterference+=1
 assert noninterference==156;checks.append('156_test_payload_variants_same_TRAIN_bytes')
 raw=TRAIN+test_header+b'WORD C trn_UPV_W03-01\nOWNED SECRET\n'+end;a=A(raw,limits);assert a==B(raw,limits)and a[2]!=expected and b'OWNED SECRET'in a[2];checks.append('new_header_counterexample_excluded_from_theorem')
 proof='reports/E1038_SOURCE_FREE_ROUTING_ARGUMENT.md';assert io.local(proof).is_file();io.write(io.BASE+'/source_free_routing_controls.json',dict(utc=io.now(),status='PASS',exhaustive_cases=cases,refused_cases=refused,full_comparison_fingerprint=digest.hexdigest(),noninterference_cases=noninterference,conditional_secondary_pass=True,new_header_changes_selection=True,analytic_argument=proof,analytic_argument_SHA256=io.sha(proof),finite_checks_not_universal_proof=True,actual_member_framing=0))
 for name,raw,expected_result in [('positive',None,True),('negative',TRAIN+TEST.replace(b'W02',b'W01'),False),('unsupported',b'UNASSIGNED\n',None)]:
  folder=root+'/pipeline_'+name;p=bind(folder+'/input',raw);cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is expected_result and a['all_owned_children_ended']
  authored=render(a);assert exact_return(dict(exit_code=0,output=authored.decode()),authored)
  for bad in [dict(exit_code=True,output=authored.decode()),dict(exit_code=0,output=authored.decode()[:-1]),dict(exit_code=0,output=authored.decode()+' '),{}]:
   try:exact_return(bad,authored);raise RuntimeError('bad original aggregate accepted')
   except ValueError:pass
  checks.append(name+'_full_pipeline_and_original_return')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','file_missing','file_mutation','file_truncation']:
   folder=root+'/'+role+'_'+fault;p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 folder=root+'/strict_bool';p=bind(folder+'/input');p['expected']['headers']=True
 try:io.validate(p,True);raise RuntimeError('bool expected accepted')
 except AssertionError:pass
 checks.append('strict_expected_integer_types')
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=2 and len({d['path']for d in r})==len(r)
 paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1038*.py')]+['tools/E1010_process_tree_v2.py',proof,io.BASE+'/source_free_routing_controls.json'];io.write('data/metadata/E1038_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,source_free_secondary_pass=True,actual_member_framing=0,runtime_files=r,bindings={p:io.sha(p)for p in paths}));print('E1038 owned byte/poison/noninterference/exhaustive/full-ledger/files/process qualification PASS; actual member unframed.')
if __name__=='__main__':main()
