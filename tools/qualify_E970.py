from pathlib import Path
import sys,copy,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E970_io as io
from tools.E970_project_A import project as A
from tools.E970_project_B import project as B
from tools.E970_claims_A import check as C
from tools.E970_claims_B import check as D
from tools.E970_ledger_assembly import assemble
from tools.E970_qualification_helpers import envelope,decisions,window_inputs,reading_and_static,fresh,POS
from tools.E970_driver import run,conditional_final
from tools.E970_claim_entry import prepare
from tools.E918_controller import pack
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def test(name,e,expected=None,refuse=False):
 outputs=[]
 for f in [A,B]:
  try:v=f(copy.deepcopy(e),envelope()['call_args'])
  except (ValueError,TypeError,KeyError,UnicodeError,OverflowError):v='REFUSED'
  outputs.append(v)
 assert outputs[0]==outputs[1],name
 if refuse:assert outputs[0]=='REFUSED',name
 else:assert outputs[0]!='REFUSED'and outputs[0]['phrase_coverage']==expected,name
 cases.append(dict(name=name,expected='REFUSED'if refuse else expected,pass_check=True));return outputs[0]
for name,body,expected in [('positive',POS,[True,True]),('ASCII case',POS.swapcase(),[True,True]),('name prefix','x'+POS,[False,True]),('name suffix',POS.replace('Cognitive','Cognitivex'),[False,True]),('other prefix',POS.replace('Optimization','xOptimization'),[True,False]),('other suffix',POS.replace('Optimization','Optimizationx'),[True,False]),('nonBMP','🙂 '+POS,[True,True]),('cutoff tail','x'*(16000-1-len('Cognitive'))+' Cognitive'+' tail',[False,False]),('cutoff EOF','x'*(16000-1-len('Cognitive'))+' Cognitive',[True,False]),('65 names','Cognitive '*65,[False,False]),('64 names','Cognitive '*64,[True,False]),('empty','',[False,False]),('error','Owned unavailable source',[False,False]),('ASCII underscore','Cognitive_Optimization',[False,False]),('Unicode boundary','éCognitive Optimization🙂',[True,True])]:test(name,envelope(body),expected,refuse=name=='65 names')
for delimiter in [' ', '\n','\t','"',"'",'[',']','(',')','{','}','<','>',',','`','.','?','/','-']:test('delimiter '+repr(delimiter),envelope('Cognitive Optimization'+delimiter),[True,True])
for name,value in [('blocks',{'content':[{'type':'text','text':'Cognitive '},{'type':'image','text':'ignored'},{'type':'text','text':'Optimization'}]}),('canonical',{'name':'Cognitive','topic':'Optimization'})]:test(name,envelope(value),[True,True])

e=envelope();e['tool_raised']=True;v=test('tool exception',e,[True,True]);assert not v['record_identity_literals_pass']and v['prediction_pass']is None
for name,mut in [('bool index',lambda e:e.update(index=True)),('wrong index',lambda e:e.update(index=1)),('bool time',lambda e:e.update(started_utc=False)),('naive time',lambda e:e.update(started_utc='2026-10-21T00:00:00')),('reverse time',lambda e:e.update(finished_utc='2026-10-20T00:00:00Z')),('flag int',lambda e:e.update(tool_raised=0)),('bool line',lambda e:e['call_args']['open'][0].update(lineno=False)),('float line',lambda e:e['call_args']['open'][0].update(lineno=0.0)),('oversized',lambda e:e.update(return_value='x'*(2**21))),('surrogate',lambda e:e.update(return_value='\ud800')),('NaN',lambda e:e.update(return_value=float('nan')))]:e=copy.deepcopy(envelope());mut(e);test(name,e,refuse=True)
p=A(envelope(),envelope()['call_args']);frames={r:dict(role=r,**p)for r in ['A','B']};claimcases=[]
def claims(name,d,expected=None,bad=False,fs=None):
 values=[]
 for f in [C,D]:
  try:ledger=assemble(copy.deepcopy(d),fs or frames,'0'*64);v=f(ledger,fs or frames)
  except (ValueError,TypeError,KeyError,UnicodeError,OverflowError):v='REFUSED'
  values.append(v)
 assert values[0]==values[1],name
 if bad:assert values[0]=='REFUSED',name
 else:assert values[0]!='REFUSED'and [values[0]['prediction_pass'],values[0]['secondary_control_prediction_pass']]==expected,name
 claimcases.append(dict(name=name,expected='REFUSED'if bad else expected,pass_check=True))
claims('positive',decisions(),[True,True]);claims('unassessed',decisions('unassessed'),[None,None]);claims('quarantine',decisions('quarantine'),[None,None]);claims('negative',decisions('negative'),[False,False])
for field,want in [('PRIMARY_IDENTITY',[False,False]),('ENCODING_RULE',[False,True]),('INPUT_CONTRACT',[False,True]),('COMPLETE_STATISTIC',[True,False]),('INDEPENDENT_CONTROL',[True,False]),('SEMANTIC_INVERSE',[True,True])]:
 d=decisions();d['claims']=[c for c in d['claims']if c['field']!=field];claims('missing '+field,d,want);ll=assemble(d,frames,'0'*64);assert C(ll,frames)['semantic_documentary_gate']is False
for scope in ['OTHER_RESOURCE','GENERAL','UNRESOLVED']:
 d=decisions();[x.update(scope=scope)for x in d['claims']];claims('scope '+scope,d,[False,False])
for confidence in ['MEDIUM','LOW']:
 d=decisions();[x.update(confidence=confidence)for x in d['claims']];claims('confidence '+confidence,d,[False,False])
for name,mut in [('old enum',lambda d:d['claims'][0].update(field='GT_MEANING')),('missing literal',lambda d:d['claims'][0].update(literal='absent')),('bool span',lambda d:d['claims'][0].update(literal_start=True)),('wrong span',lambda d:d['claims'][0].update(literal_start=0)),('bad note',lambda d:d.update(observations=[False])),('surrogate note',lambda d:d.update(observations=['\ud800'])),('duplicate',lambda d:d['claims'].append(copy.deepcopy(d['claims'][0]))),('unknown schema',lambda d:d.update(extra=True))]:d=decisions();mut(d);claims(name,d,bad=True)
f=copy.deepcopy(frames);[x.update(record_identity_literals_pass=False)for x in f.values()];claims('identity refusal',decisions(),bad=True,fs=f)
f=copy.deepcopy(frames);f['B']['window']='changed';claims('different common body',decisions(),bad=True,fs=f)
f=copy.deepcopy(frames)
for x in f.values():x['window']+=' GENERATOR';x['window_UTF8_SHA256']=hashlib.sha256(x['window'].encode()).hexdigest()
claims('ambiguous literal',decisions(),bad=True,fs=f);d=decisions();d['claims'][1]['literal_start']=f['A']['window'].index('GENERATOR');claims('explicit ambiguous literal',d,[True,True],fs=f)
for count in [25,26]:
 text=' '.join('w'+str(i)for i in range(count));fs={r:dict(role=r,window=text,window_UTF8_SHA256=hashlib.sha256(text.encode()).hexdigest(),record_identity_literals_pass=True)for r in ['A','B']};d=decisions('unassessed');ledger=assemble(d,fs,'0'*64);ledger['roles']['A']['assessable']=ledger['roles']['B']['assessable']=True;ledger['roles']['A']['claims']=[dict(field='OTHER',scope='UNRESOLVED',literal=text,start=0,end=len(text),interpretation='Owned.',confidence='LOW')]
 vals=[]
 for checker in [C,D]:
  try:vals.append(checker(ledger,fs))
  except ValueError:vals.append('REFUSED')
 assert vals[0]==vals[1]and(vals[0]=='REFUSED'if count==26 else vals[0]['global_literal_words']==25);claimcases.append(dict(name='global words '+str(count),pass_check=True))
ledger=assemble(decisions(),frames,'0'*64);ledger['roles']['B']['claims']=[];assert C(ledger,frames)==D(ledger,frames)and C(ledger,frames)['P0']=='NOT_READY_TECHNICAL_GATE';claimcases.append(dict(name='readiness disagreement',pass_check=True))

full=[]
for kind in ['positive','negative','unassessed','quarantine','refusal','tool_exception']:
 stem=root+'/full_'+kind;c,out,dest=window_inputs(stem,kind);fresh('build_E970_OP.py',['--owned',c,out,dest],stem+'/outer_window');a=io.read(dest)
 if kind=='refusal':
  assert not a['window_ready']and a['P0']=='PASS_SCOPED_PROVENANCE';v=conditional_final(dest,stem+'/conditional_final.json');assert v['prediction_pass']is None and not io.local(stem+'/ledger.json').exists()
 else:
  static,config=reading_and_static(stem,dest,kind);fresh('final_E970.py',['--owned',static],stem+'/outer_claims');v=io.read(config['dest']);expected={'positive':[True,True],'negative':[False,False],'unassessed':[None,None],'quarantine':[None,None],'tool_exception':[None,None]}[kind];assert[v['prediction_pass'],v['secondary_control_prediction_pass']]==expected
 assert v['all_owned_children_ended'];full.append(dict(kind=kind,final=config['dest']if kind!='refusal'else stem+'/conditional_final.json',P0=v['P0'],P1=v['P1']))
partials=[]
for phase in ['window','claims']:
 for role in ['A','B']:
  for fault in ['failure','missing','deadline']:
   stem=root+'/partial_'+phase+'_'+role+'_'+fault;c,out,dest=window_inputs(stem)
   if phase=='claims':
    run('window',c,out,dest,True);static,cfg=reading_and_static(stem,dest);prepare(static,True);c,out,dest=cfg['runtime_config_path'],cfg['out'],cfg['dest']
   v=run(phase,c,out,dest,True,role,fault);assert v['P0']=='PARTIAL_REQUIRED_'+phase.upper()+'_ACTOR'and v['prediction_pass']is None and v['all_owned_children_ended'];partials.append(dict(phase=phase,role=role,fault=fault,final=dest))
strict=[]
for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'[] trailing',b'\xff']:
 try:io.decode(raw)
 except (ValueError,UnicodeError,json.JSONDecodeError):strict.append(True)
 else:raise AssertionError('strict JSON accepted')
try:pack([('x',1),('x',2)])
except ValueError:duplicate=True
else:raise AssertionError('duplicate final')
t=io.owned([io.WORKER,'-I','-S','-B','-c','print(1)'],root+'/standalone',20);io.write(root+'/standalone_terminal.json',t);assert t['returncode']==0 and t['child_ended']
io.write(io.BASE+'/qualification.json',dict(status='PASS',owned_synthetic_only=True,network_requests=0,cases=cases,claim_cases=claimcases,fresh_full_outer_flows=full,injected_real_owned_actor_partial_controls=partials,strict_JSON_refusals=strict,duplicate_final_key_refused=duplicate,all_owned_children_ended=True,actual_source_paths_not_created=True));print('E970 owned qualification passed; no actual source open or source body.')
