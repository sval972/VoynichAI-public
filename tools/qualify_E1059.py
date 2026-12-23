from pathlib import Path
import sys,json,copy,re,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1059_io as io
from tools.E1059_claim_specs import specifications
from tools.E1059_contract_A import resolve,render
from tools.E1059_auditor_B import select,links
from tools.E1059_context_A import validate as contextA,text_check as textA
from tools.E1059_context_B import validate as contextB,text_check as textB
from tools.E1059_driver import run
Q=io.BASE+'/qualification/v1';io.local(Q).mkdir(parents=True,exist_ok=False);checks=[]

def check(name,ok):
 assert ok,name
 checks.append(name)

def selector_case(name,obj,path,op,wanted,valid=True,field=None,raw=None):
 s=dict(path=path,operation=op,expected=wanted)
 if field is not None:s['field']=field
 data=raw if raw is not None else json.dumps(obj,ensure_ascii=True).encode('ascii');values=[]
 for fn in [resolve,select]:
  try:result=fn(data,s)
  except Exception:result=None
  values.append(result)
 check(name,values[0]==values[1]and((values[0]==wanted and type(values[0])is int)if valid else values==[None,None]))
for value in [-9,0,1,25,19525]:selector_case('integer_'+str(value),{'x':value},['x'],'value',value)
for value in [False,True,None,1.0,'1',[],{}]:selector_case('noninteger_'+str(type(value)),{'x':value},['x'],'value',1,False)
selector_case('list_index',{'x':[7]},['x',0],'value',7)
for path in [['absent'],['x',-1],['x',True],['x','0'],['x',1],['x',0,'child'],[],['.']]:selector_case('invalid_path_'+str(path),{'x':[7]},path,'value',7,False)
for size in [0,1,8,41]:selector_case('length_'+str(size),{'x':[None]*size},['x'],'length',size)
for value in ['',{},None,True]:selector_case('length_wrong_type_'+str(type(value)),{'x':value},['x'],'length',0,False)
for flags in [[],[True],[False],[True,False,True]]:selector_case('count_true_'+str(flags),{'x':[{'ok':x}for x in flags]},['x'],'count_true',sum(flags),field='ok')
for value in [None,0,1,'True',{}]:selector_case('count_nonbool_'+str(type(value)),{'x':[{'ok':value}]},['x'],'count_true',0,False,field='ok')
selector_case('count_missing',{'x':[{}]},['x'],'count_true',0,False,field='ok');selector_case('unknown_operation',{'x':7},['x'],'unknown',7,False);selector_case('expected_bool',{'x':1},['x'],'value',True,False);selector_case('duplicate_JSON',None,['x'],'value',1,False,raw=b'{"x":1,"x":1}');selector_case('nonfinite_JSON',None,['x'],'value',0,False,raw=b'{"x":NaN}');selector_case('invalid_UTF8',None,['x'],'value',0,False,raw=b'{"x":"\xff"}');selector_case('surrogate',None,['x'],'value',0,False,raw=br'{"x":"\ud800"}')

def contexts():
 common=dict(P0='PASS_SCOPED_PROVENANCE',all_owned_children_ended=True)
 design=dict(rank=11,full_design_rank=14,nullity=5,additional_aliases=3,minimum_additional_profile_rows=3,contrasts=[{'estimable':i<25}for i in range(41)])
 return dict(E1053_partial=dict(P0='PARTIAL_ORIGINAL_AGGREGATE_DELIVERY_TRUNCATED',prediction_pass=None,no_replay_or_result_mining=True,normal_reading_return_and_closure_not_backfilled=True,original_intent_consumed_TRUNCATED=True),E1054=dict(common,prediction_pass=True,secondary_prediction_pass=True,source_inputs=0,native_inputs=0,projection=dict(complete_ledgers_identical=True,counts=dict(profiles=19525,zero_delta=1135,positive_delta=5380,negative_delta=13010,strictly_nondegenerate_profiles=1089))),E1056=dict(common,source_identity_after=True,projection=dict(named_entry_count=0,zero_named_entries=True,entries=[])),E1057=dict(common,primary=True,PDF_byte_correspondence='NOT_VERIFIED',projection=dict(status='NORMAL_RECORD',entry_count=1,identity=dict(ID=True,title=True,authors=True),dates={k:dict(day_equals_prior=True)for k in ['published','updated']})),E1058=dict(common,primary=True,complete_ledgers_identical=True,response_values=0,native_transcription_body_reads=0,projection=[dict(design=copy.deepcopy(design))for _ in range(6)]),OP012=dict(common,status='COMPLETE_LITERAL_OCCURRENCE_INDEX',input_identity_after=True,source_body_reads=0,source_requests=0,projection=dict(coverage=dict(selected_files=1453),records=[{}for _ in range(2271)])),OP012_exposure=dict(no_URL_digest_page_or_role_join=True,old_required_helper_index_contract_AGENTS_unchanged=True),OP013=dict(common,status='LOCAL_DRAFT_PACKET_READY_NOT_ANNOTATED',packet_ready=True,input_identity_after=True,case_count=6,reviewer_count=0,source_pixel_decodes=0,source_image_human_views=0,source_requests=0),OP013_exposure=dict(original_E813_outcome_unchanged=True,real_responses=0))
base=contexts();check('both_context_positive',contextA(base)and contextB(base))
mutations=[('E1053_partial',['prediction_pass'],False),('E1053_partial',['no_replay_or_result_mining'],False),('E1053_partial',['normal_reading_return_and_closure_not_backfilled'],False),('E1053_partial',['original_intent_consumed_TRUNCATED'],False),('E1054',['source_inputs'],1),('E1054',['native_inputs'],False),('E1054',['prediction_pass'],False),('E1056',['projection','named_entry_count'],1),('E1056',['projection','named_entry_count'],False),('E1056',['projection','zero_named_entries'],False),('E1057',['PDF_byte_correspondence'],'VERIFIED'),('E1057',['projection','identity','ID'],False),('E1057',['projection','entry_count'],True),('E1057',['projection','dates','updated','day_equals_prior'],False),('E1058',['response_values'],1),('E1058',['native_transcription_body_reads'],False),('E1058',['projection',5,'design','rank'],14),('E1058',['projection',0,'design','contrasts',0,'estimable'],1),('OP012',['source_body_reads'],1),('OP012_exposure',['no_URL_digest_page_or_role_join'],False),('OP012_exposure',['old_required_helper_index_contract_AGENTS_unchanged'],False),('OP013',['reviewer_count'],1),('OP013',['source_image_human_views'],1),('OP013',['source_pixel_decodes'],1),('OP013',['packet_ready'],False),('OP013_exposure',['original_E813_outcome_unchanged'],False),('OP013_exposure',['real_responses'],1)]
for name,path,value in mutations:
 c=copy.deepcopy(base);node=c[name]
 for key in path[:-1]:node=node[key]
 node[path[-1]]=value
 for fn in [contextA,contextB]:
  try:fn(c);ok=False
  except Exception:ok=True
  check('context_refusal_'+name+str(path)+fn.__module__,ok)

template=io.local('papers/component_cipher_controls/v021_template.md').read_text(encoding='utf8');check('required_context_text',textA(template)and textB(template))
for clause in ['PDF byte correspondence stays NOT_VERIFIED','E007sampling gate remains','consumed partial stays unassessed','unannotated draft','No paper has been submitted']:
 broken=template.replace(clause,'OWNED_REPLACEMENT')
 for fn in [textA,textB]:
  try:fn(broken);ok=False
  except Exception:ok=True
  check('text_boundary_'+clause+fn.__module__,ok)
claims=[dict(id='C1',label='A',value=7),dict(id='C2',label='B',value=0)];check('render_exact',render('{{A}} and {{B}}',claims)=='7 (C1) and 0 (C2)')
for bad_template,bad_claims in [('x',claims),('{{A}} {{B}} {{C}}',claims),('{{A}} {{B}}',[claims[0],dict(claims[1],id='C1')]),('{{A}} {{B}}',[claims[0],dict(claims[1],label='A')])]:
 try:render(bad_template,bad_claims);ok=False
 except Exception:ok=True
 check('render_refusal_'+str(len(checks)),ok)

counter=0
def fixture():
 global counter
 stem=Q+'/case_'+str(counter);counter+=1;root=io.local(stem);root.mkdir();old=stem+'/oldpaper';io.local(old).mkdir();io.local(old+'/manuscript.md').open('x').write('OWNED EARLIER MANUSCRIPT\n');io.local(old+'/asset.txt').open('x').write('OWNED SUPPORT\n');io.local(old+'/claim_table.md').open('x').write('# OWNED prior table\n\n[old](../oldpaper/manuscript.md)\n');prior=stem+'/prior_claims.json';io.write(prior,[dict(id='C1',value=1),dict(id='C2',value=2)]);ctx=contexts();paths={}
 for key,value in ctx.items():path=stem+'/'+key+'.json';io.write(path,value);paths[key]=path
 new_specs=[]
 for i,spec in enumerate(specifications()):
  scope=spec['source'].split('/')[1];new_specs.append(dict(spec,id='C'+str(i+3),source=paths[scope]))
 owned_template=re.sub(r'\]\([^)]+\)','](../oldpaper/manuscript.md)',template);t=stem+'/template.md';io.local(t).open('x',encoding='utf8',newline='\n').write(owned_template);oldfiles={x.relative_to(R).as_posix():io.sha(x.relative_to(R).as_posix())for x in io.local(old).iterdir()};inputs=set(oldfiles)|{prior,t}|set(paths.values());plan=dict(prior_claims=prior,old_paper=old,new_paper=stem+'/newpaper',old_files=oldfiles,claims=new_specs,template=t,contexts=[dict(key=k,path=v,SHA256=io.sha(v))for k,v in paths.items()],inherited_claims=2,new_claims=20,artifact_root=stem+'/artifacts',input_bindings={p:io.sha(p)for p in inputs},metadata_file_cap=8*2**20,metadata_total_cap=64*2**20,actor_seconds=60);return stem,dict(plan=plan,faults={})

def flow(name,faults=None):
 stem,c=fixture();c['faults']=faults or {};config=stem+'/config.json';io.write(config,c);a=run(config,stem+'/run',True);io.write(stem+'/audit.json',a)
 if faults:
  value=next(iter(faults.values()))
  if value=='disagreement':ok=a['P1']=='WITNESS_DISAGREEMENT'and a['projection']is None
  elif 'artifact'in faults and value!='old_file_mutation':ok=a['P1']=='CONTRACT_REFUSAL'and a['projection']is None
  else:ok=a['P0']!='PASS_SCOPED_PROVENANCE'
 else:ok=a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='PASS_SELECTED_CLAIMS_CONTEXT_LINEAGE_LINKS'and a['total_claims']==22 and a['earlier_files_byte_unchanged']==3 and a['old_claim_table_prefix_exact']and a['selected_context_constraints_pass']and a['local_links_checked']>0
 check('full_flow_'+name,ok);return a
positive=flow('positive')
for role in ['A','B']:
 for fault in ['failure','missing','deadline','wrong_pid','disagreement']:flow(role+'_'+fault,{role:fault})
for mutation in ['manuscript','table_prefix','inherited_claim','new_claim','extra_file','lineage','old_file_mutation']:flow('artifact_'+mutation,{'artifact':mutation})
stem,c=fixture();check('owned_plan_positive',io.validate(c,True))
for key,value in [('prior_claims','results/E1051/v1/claims.json'),('new_paper','papers/component_cipher_controls/outside'),('artifact_root','results/outside')]:
 v=copy.deepcopy(c);v['plan'][key]=value
 try:io.validate(v,True);ok=False
 except Exception:ok=True
 check('plan_path_refusal_'+key,ok)
for key,value in [('inherited_claims',True),('new_claims',True),('metadata_file_cap',1),('metadata_total_cap',1)]:
 v=copy.deepcopy(c);v['plan'][key]=value
 try:io.validate(v,True);ok=False
 except Exception:ok=True
 check('plan_type_cap_'+key,ok)
out=io.render(positive);check('bounded_audit_no_paper_body',len(out)<=2048 and b'Independent evidence'not in out and b'OWNED'not in out and b'P0'in out);ret=dict(exit_code=0,output=out.decode());check('whole_receipt',io.exact_return(ret,out))
for mutation in [dict(exit_code=1),dict(output=out.decode()[:-1]),dict(session_id=2)]:
 try:io.exact_return(dict(ret,**mutation),out);ok=False
 except Exception:ok=True
 check('receipt_refusal_'+str(len(checks)),ok)
io.storage();files=[x.relative_to(R).as_posix()for x in io.local(Q).rglob('*')if x.is_file()]+[x.relative_to(R).as_posix()for x in(R/'tools').glob('*E1059*.py')];io.write('data/metadata/E1059_qualification.json',dict(utc=io.now(),status='PASS',checks=len(checks),cases=checks,bindings={p:io.sha(p)for p in files},owned_result_metadata_context_and_earlier_paper_fixtures_only=True,actual_source_synthesis_started=False,all_owned_children_ended=True));print('E1059 strict selector/context/display/lineage/link/process qualification PASS; '+str(len(checks))+' checks, no actual source synthesis.')
