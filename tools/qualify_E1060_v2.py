from pathlib import Path
import sys,json,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1060_io as io
from tools.E1060_selector_A import project as A,PREFIX,SUFFIX
from tools.E1060_selector_B import project as B
from tools.E1060_owned import bind,envelope
from tools.E1060_capture import link
from tools.E1060_driver import run
root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);checks=0;call=io.read(io.SPEC)['call']
def check(v,bad=False):
 global checks
 e=envelope(v);vals=[]
 for f in [A,B]:
  try:r=f(e,call)
  except Exception:r='REFUSED'
  vals.append(r)
 assert vals[0]==vals[1]and(vals[0]=='REFUSED')==bad;checks+=1;return vals[0]
for v in [None,False,True,0,1,1.25,-7,'',[],{},'NO_RESULTS',{'content':[{'type':'text','text':'OWNED documentation YYMM'}]},dict(z='\x00\x08\x0c\x1f\x7f\"\\/\r\n\t é𐐀',a=[None,True,False,{'f':1.25}])]:check(v)
for c in range(128):check(chr(c))
for n in [128,255,256,2047,2048,65535,65536,1114111]:check(chr(n))
for v in ['\ud800','\udfff',float('nan'),float('inf'),{'isError':1}]:check(v,True)
for v in [{'isError':True,'content':[dict(type='text',text='OWNED SECRET')]},dict(isError=False)]:check(v)
padding=49152-len((PREFIX+'""'+SUFFIX).encode());assert check('x'*padding)['view_bytes']==49152;check('x'*(padding+1),True)
for field,value in [('index',True),('index',1),('tool_raised',1),('started_utc','2026-10-23T00:00:00'),('finished_utc','2020-01-01T00:00:00Z'),('call_args',{})]:
 e=envelope('OWNED');e[field]=value
 for f in [A,B]:
  try:f(e,call)
  except Exception:checks+=1
  else:raise AssertionError('invalid envelope')
e=envelope('OWNED',True);assert A(e,call)==B(e,call)and A(e,call)['view']is None;checks+=1
p=bind(root+'/linked',dict(content=[dict(type='text',text='OWNED prose')]));raw=io.local(p['raw']).read_bytes();orig=io.local(p['original']).read_bytes();assert link(raw,orig,p)is True;checks+=1
end=raw.rfind(b'}');padded=raw[:end]+b' '*(4194304-len(raw))+raw[end:];assert len(padded)==4194304 and link(padded,orig,p)is True and link(padded+b' ',orig,p)is None;checks+=1
for kind in ['different_original','extra_field','bad_date','duplicate_key','bad_utf8','overcap']:
 raw2=raw;orig2=orig
 if kind=='different_original':orig2=b'"OTHER"'
 elif kind=='extra_field':e=io.read(p['raw']);e['extra']=1;raw2=json.dumps(e).encode()
 elif kind=='bad_date':e=io.read(p['raw']);e['started_utc']='BAD';raw2=json.dumps(e).encode()
 elif kind=='duplicate_key':raw2=b'{"index":0,"index":0}'
 elif kind=='bad_utf8':raw2=b'\xff'
 else:raw2=b'x'*4194305
 try:ok=link(raw2,orig2,p)
 except Exception:ok=False
 assert ok is not True;checks+=1
for i,fault in enumerate([None]+[f+':'+r for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
 qroot=root+'/flow_'+str(i);pr=bind(qroot,dict(owned='YYMM and entry date scope'));cfg=dict(problem=pr)
 if fault:f,r=fault.split(':');cfg['faults']={r:f}
 cp=qroot+'/config.json';io.write(cp,cfg);a=run(cp,qroot+'/run',True)
 if fault:assert a['P0']!='PASS_SCOPED_PROVENANCE'
 else:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['complete_ledgers_identical']and a['projection']['view']
 assert a['all_owned_children_ended'];checks+=1
from tools.E1060_lifecycle import record
from tools.E1060_assessment import check as assess,FLAGS,ID
blank=dict(flags={k:None for k in FLAGS},identifier_event_role='UNASSESSED',usable_documentation_observed=False,evidence=[],explanation='Owned unavailable window',semantic_observers=1)
assert assess(blank,'NO_RESULTS')['prediction_pass']is None;checks+=1
positive=copy.deepcopy(blank);positive.update(usable_documentation_observed=True,evidence=[dict(question=FLAGS[0],URL=ID,anchor='Owned calendar year and month',scope='identifier')]);positive['flags'][FLAGS[0]]=True;assert assess(positive,'Owned calendar year and month')['prediction_pass']is None;checks+=1
for key in ['flag_type','missing_anchor','wrong_URL','wrong_scope','unavailable_positive','too_many_quote_words','role_without_support','observer_type']:
 v=copy.deepcopy(positive);source='Owned calendar year and month'
 if key=='flag_type':v['flags'][FLAGS[0]]=1
 elif key=='missing_anchor':v['evidence'][0]['anchor']='ABSENT'
 elif key=='wrong_URL':v['evidence'][0]['URL']='https://other.example/'
 elif key=='wrong_scope':v['evidence'][0]['scope']='feed.updated'
 elif key=='unavailable_positive':v['usable_documentation_observed']=False
 elif key=='too_many_quote_words':source=' '.join(['Owned']*26);v['evidence'][0]['anchor']=source
 elif key=='role_without_support':v['identifier_event_role']='SUBMISSION'
 else:v['semantic_observers']=True
 try:assess(v,source)
 except Exception:checks+=1
 else:raise AssertionError('bad semantic record')
# Exercise whole-view byte identity with a source-free local predicate.
owned=b'OWNED COMPLETE ASCII\n';valid=dict(exit_code=0,output=owned.decode())
for r,want in [(valid,True),(dict(exit_code=1,output=owned.decode()),False),(dict(exit_code=0,output=owned.decode()[:-1]),False),(dict(exit_code=0,output=owned.decode(),session_id=1),False)]:
 got=type(r['exit_code'])is int and r['exit_code']==0 and not r.get('session_id')and type(r['output'])is str and r['output'].encode()==owned;assert got==want;checks+=1
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1060*')if p.is_file()and p.suffix=='.py'];paths+=['tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1010_process_tree_v2.py','data/metadata/E1060_input_spec.json'];io.write('data/metadata/E1060_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_calls=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1060 owned whole-value encoding/envelope/caps/process/receipt qualification PASS; no source call.')
