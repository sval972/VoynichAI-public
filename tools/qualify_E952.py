from pathlib import Path
import sys,copy,hashlib,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
from tools.E952_window_A import build as WA
from tools.E952_window_B import build as WB
from tools.E952_claims_A import check as CA
from tools.E952_claims_B import check as CB
from tools.E952_driver import run,unavailable_final,validate_claim_flow
for p in (R/'tools').glob('*E952*.py'):ast.parse(p.read_text('utf8'))
q=io.BASE+'/qualification';io.local(q).mkdir(parents=True,exist_ok=False)
body='Reference ink pixels are labelled.\nTraining data for this release.\nOwned evaluation context.\n'
def fixture(root,bodytext=body):
 io.local(root).mkdir(parents=True,exist_ok=False);sources={};frames={}
 for role in ['A','B']:
  eol='\n'if role=='A'else'\r\n';before='Owned cover text.'+eol;heading='IV. CREATION OF'+eol;section=bodytext.replace('\n',eol);nexthead='V. EVALUATION ON'+eol;lo=len(before)+len(heading);hi=lo+len(section);text=before+heading+section+nexthead+'OWNED EXCLUDED PARTICIPANT BODY';p=root+'/'+role+'_page3.txt';raw=text.encode();io.local(p).open('xb').write(raw)
  spec=dict(role=role,source_path=p,source_SHA256=io.sha(p),source_page_text_scalars=len(text),start_after_heading=lo,end_before_next_heading=hi,selected_section_scalars=hi-lo,next_section_boundary=dict(PDF_page=3,Roman='V',start=hi),prior_fullpage_machine_processed_and_DEVELOPMENT_quarantined=True)
  outline=dict(role=role,headings=[dict(PDF_page=3,Roman='IV',derived_title='creationof',start=len(before),end=lo,raw_line=heading),dict(PDF_page=3,Roman='V',derived_title='evaluationon',start=hi,end=hi+len(nexthead),raw_line=nexthead)],page_counts=[dict(PDF_page=3,text_scalars=len(text))]);sources[role]=dict(spec=spec,outline=outline);frames[role]=WA(raw,spec,outline);assert frames[role]==WB(raw,spec,outline)
 return sources,frames
sources,frames=fixture(q+'/base');windowcases=[]
def wcase(name,raw,spec,outline,refused=False):
 result=[]
 for f in [WA,WB]:
  try:v=f(raw,spec,outline);status='COMPLETE'
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):v=None;status='REFUSED'
  result.append((status,v))
 assert result[0]==result[1],name;assert(result[0][0]=='REFUSED')is refused,name;windowcases.append(dict(name=name,status=result[0][0]))
base=sources['A'];raw=io.local(base['spec']['source_path']).read_bytes();wcase('positive',raw,base['spec'],base['outline']);b=sources['B'];wcase('CRLF',io.local(b['spec']['source_path']).read_bytes(),b['spec'],b['outline'])
for name,change in [('role',lambda s,o:s.update(role='B')),('hash',lambda s,o:s.update(source_SHA256='0'*64)),('boolstart',lambda s,o:s.update(start_after_heading=True)),('empty',lambda s,o:s.update(start_after_heading=s['end_before_next_heading'])),('count',lambda s,o:s.update(source_page_text_scalars=1)),('size',lambda s,o:s.update(selected_section_scalars=1)),('boundarypage',lambda s,o:s['next_section_boundary'].update(PDF_page=4)),('boolboundary',lambda s,o:s['next_section_boundary'].update(start=False)),('typedpage',lambda s,o:s['next_section_boundary'].update(PDF_page=True)),('Romanboundary',lambda s,o:s['next_section_boundary'].update(Roman='III')),('outsidepath',lambda s,o:s.update(source_path='../x')),('wrongheadingend',lambda s,o:o['headings'][0].update(end=1)),('firstliteral',lambda s,o:o['headings'][0].update(raw_line='Wrong')),('nextliteral',lambda s,o:o['headings'][1].update(raw_line='X'+o['headings'][1]['raw_line'][1:])),('duplicatefirst',lambda s,o:o['headings'].append(copy.deepcopy(o['headings'][0]))),('duplicatenext',lambda s,o:o['headings'].append(copy.deepcopy(o['headings'][1]))),('nextsection',lambda s,o:o['headings'][1].update(start=1)),('boolheading',lambda s,o:o['headings'][0].update(start=False)),('missingnext',lambda s,o:o['headings'].pop()),('EOFoverrun',lambda s,o:s.update(end_before_next_heading=s['source_page_text_scalars'])),('crossnext',lambda s,o:s.update(end_before_next_heading=s['end_before_next_heading']+1,selected_section_scalars=s['selected_section_scalars']+1))]:
 s=copy.deepcopy(base['spec']);o=copy.deepcopy(base['outline']);change(s,o);wcase(name,raw,s,o,True)
for name,b in [('UTF8',b'\xff'),('surrogate',b'\xed\xa0\x80'),('rawcap',b'x'*80001)]:s=copy.deepcopy(base['spec']);s['source_SHA256']=hashlib.sha256(b).hexdigest();wcase(name,b,s,base['outline'],True)
for n,refused in [(4096,False),(4097,True)]:
 first='IV. CREATION OF\n';section='x'*(n-1)+'\n';following='V. EVALUATION ON\n';t=first+section+following+'OWNED EXCLUDED';p=q+'/boundary'+str(n)+'.txt';io.local(p).open('xb').write(t.encode());lo=len(first);hi=lo+n;s=copy.deepcopy(base['spec']);s.update(source_path=p,source_SHA256=io.sha(p),source_page_text_scalars=len(t),start_after_heading=lo,end_before_next_heading=hi,selected_section_scalars=n,next_section_boundary=dict(PDF_page=3,Roman='V',start=hi));o=copy.deepcopy(base['outline']);o['headings'][0].update(start=0,end=lo,raw_line=first);o['headings'][1].update(start=hi,end=hi+len(following),raw_line=following);o['page_counts'][0]['text_scalars']=len(t);wcase('slice'+str(n),t.encode(),s,o,refused)
def claim(field,literal,window,scope='CURRENT_GRPOLY_REFERENCE',abstraction='INK_PIXELS',confidence='HIGH'):
 start=window.index(literal);return dict(field=field,scope=scope,literal=literal,start=start,end=start+len(literal),interpretation='Owned explicit source statement, not physical truth.',confidence=confidence,abstraction=abstraction)
def ledger_for(f,positive=True):
 records={}
 for role in ['A','B']:
  w=f[role]['window'];claims=[claim('GT_DEFINITION','Reference ink pixels are labelled.',w),claim('ROLE_TRAIN','Training data for this release.',w)]if positive else[]
  records[role]=dict(role=role,source_window_SHA256=f[role]['window_UTF8_SHA256'],assessable=True,claims=claims,observations=['Owned fixture only.'],inferences=[],unknowns=['Physical truth not tested.'],public_native_text_example_observed=False)
 return dict(roles=records,reading_return_SHA256='0'*64)
baseledger=ledger_for(frames);claimcases=[]
def ccase(name,c,f=frames,primary=True,secondary=True,refused=False,P0='PASS_SCOPED_PROVENANCE'):
 result=[]
 for func in [CA,CB]:
  try:v=func(c,f);status='COMPLETE'
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):v=None;status='REFUSED'
  result.append((status,v))
 assert result[0]==result[1],name;assert(result[0][0]=='REFUSED')is refused,name
 if not refused:assert result[0][1]['prediction_pass']is primary and result[0][1]['secondary_TRAIN_prediction_pass']is secondary and result[0][1]['P0']==P0,name
 claimcases.append(dict(name=name,status=result[0][0],prediction_pass=primary,secondary_TRAIN_prediction_pass=secondary));return result[0][1]
ccase('positive',baseledger);ccase('negative',ledger_for(frames,False),primary=False,secondary=False)

c=copy.deepcopy(baseledger);c['roles']['A']['claims'][0]['scope']='CURRENT_2016_REFERENCE';ccase('old2016enum_refused',c,primary=None,secondary=None,refused=True)
for field in ['ROLE_TEST','ROLE_DEV']:
 c=copy.deepcopy(baseledger)
 for role in ['A','B']:c['roles'][role]['claims'][1]['field']=field
 ccase('notTRAIN_'+field,c,primary=True,secondary=False)
for field in ['GT_CREATION','GT_UNCERTAINTY']:
 c=copy.deepcopy(baseledger)
 for role in ['A','B']:c['roles'][role]['claims'][0]['field']=field
 ccase('notDEFINITION_'+field,c,primary=False,secondary=True)

for abstraction in ['UNKNOWN','LAYOUT_REGIONS','TEXT_LINES','TRANSCRIPTION','OTHER']:
 c=copy.deepcopy(baseledger)
 for role in ['A','B']:c['roles'][role]['claims'][0]['abstraction']=abstraction
 ccase('notink_'+abstraction,c,primary=False)
for scope in ['CURRENT_PAPER_GENERAL','OTHER_NAMED_RESOURCE','UNRESOLVED']:
 c=copy.deepcopy(baseledger)
 for role in ['A','B']:
  for row in c['roles'][role]['claims']:row['scope']=scope
 ccase('wrongscope_'+scope,c,primary=False,secondary=False)
for confidence in ['MEDIUM','LOW']:
 c=copy.deepcopy(baseledger)
 for role in ['A','B']:
  for row in c['roles'][role]['claims']:row['confidence']=confidence
 ccase('notHIGH_'+confidence,c,primary=False,secondary=False)
c=ledger_for(frames,False)
for role in ['A','B']:c['roles'][role]['assessable']=False
ccase('unassessable',c,primary=None,secondary=None)
c=copy.deepcopy(baseledger);c['roles']['A']['assessable']=False;ccase('versiondisagreement',c,primary=None,secondary=None,P0='NOT_READY_TECHNICAL_GATE')
c=copy.deepcopy(baseledger);c['roles']['A']['public_native_text_example_observed']=True;ccase('quarantine',c,primary=None,secondary=None)
for name,change in [('boolspan',lambda x:x['claims'][0].update(start=True)),('wrongliteral',lambda x:x['claims'][0].update(literal='Wrong')),('duplicate',lambda x:x['claims'].append(copy.deepcopy(x['claims'][0]))),('unknownenum',lambda x:x['claims'][0].update(scope='OTHER_YEAR')),('hash',lambda x:x.update(source_window_SHA256='f'*64)),('role',lambda x:x.update(role='B')),('typedassessable',lambda x:x.update(assessable=1)),('typedpublicflag',lambda x:x.update(public_native_text_example_observed=0)),('longnote',lambda x:x.update(observations=['x'*2001])),('surrogatenote',lambda x:x.update(unknowns=['\ud800'])),('emptyunknown',lambda x:x.update(assessable=False,unknowns=[])),('notelist',lambda x:x.update(inferences='Wrong'))]:c=copy.deepcopy(baseledger);change(c['roles']['A']);ccase(name,c,primary=None,secondary=None,refused=True)
c=copy.deepcopy(baseledger);c['reading_return_SHA256']='x';ccase('readinghash',c,primary=None,secondary=None,refused=True)
for n in [25,26]:
 f={};c=dict(roles={},reading_return_SHA256='0'*64)
 for role,count in [('A',13),('B',n-13)]:
  w=' '.join('word'for _ in range(count));f[role]=dict(role=role,window=w,window_UTF8_SHA256=hashlib.sha256(w.encode()).hexdigest());row=dict(role=role,source_window_SHA256=f[role]['window_UTF8_SHA256'],assessable=True,claims=[claim('OTHER',w,w,scope='CURRENT_PAPER_GENERAL',abstraction='UNKNOWN')],observations=[],inferences=[],unknowns=[],public_native_text_example_observed=False);c['roles'][role]=row
 ccase('wordbudget'+str(n),c,f,False,False,n==26)
entries=[];positiveconfig=None;positivewindowconfig=None
def full(name,positive=True,changeledger=None,bodytext=body):
 global positiveconfig,positivewindowconfig
 root=q+'/full_'+name;s,f=fixture(root,bodytext);config=root+'/window_config.json';io.write(config,dict(sources=s));wa=run('window',config,root+'/window',root+'/window_audit.json',synthetic=True);assert wa['P0']=='PASS_SCOPED_PROVENANCE'and wa['window_ready'];framepaths={x['role']:x['result']for x in wa['actors']};fs={role:io.read(path)['result']for role,path in framepaths.items()}
 projection=root+'/projection.txt';io.local(projection).open('xb').write(b'OWNED QUALIFICATION READING SURROGATE ONLY\n');intent=root+'/intent.json';io.write(intent,dict(original_once=True,whole_both_windows=True,projection_path=projection,projection_SHA256=io.sha(projection),window_audit_SHA256=io.sha(root+'/window_audit.json'),qualification_only=True));ret=root+'/return.json';io.write(ret,dict(status='COMPLETE_WINDOW',original_once=True,intent_SHA256=io.sha(intent),projection_SHA256=io.sha(projection),qualification_only=True));c=ledger_for(fs,positive);c['reading_return_SHA256']=io.sha(ret)
 if changeledger:changeledger(c)
 lp=root+'/ledger.json';io.write(lp,c);cfg=root+'/claim_config.json';io.write(cfg,dict(window_audit_path=root+'/window_audit.json',window_audit_SHA256=io.sha(root+'/window_audit.json'),reading_intent_path=intent,reading_return_path=ret,reading_return_SHA256=io.sha(ret),frame_paths=framepaths,ledger_path=lp));a=run('claims',cfg,root+'/claims',root+'/final.json',synthetic=True);entries.append(dict(name=name,window_audit=root+'/window_audit.json',final=root+'/final.json'));return a,cfg,config
a,positiveconfig,positivewindowconfig=full('positive');assert a['prediction_pass']is a['secondary_TRAIN_prediction_pass']is True
a,_,_=full('negative',False,bodytext='Owned evaluation description, with no qualifying reference or training statement.\n');assert a['prediction_pass']is a['secondary_TRAIN_prediction_pass']is False
def uncertain(c):
 for role in ['A','B']:c['roles'][role]['assessable']=False
a,_,_=full('unassessable',False,uncertain);assert a['prediction_pass']is None and a['P1']=='NOT_READY_ESSENTIAL_TEXT_MEANING'
a,_,_=full('quarantine',True,lambda c:c['roles']['A'].update(public_native_text_example_observed=True));assert a['prediction_pass']is None and a['P1']=='QUARANTINED_PUBLIC_NATIVE_TEXT'
a,_,_=full('badledger',True,lambda c:c.update(reading_return_SHA256='0'*64));assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_CLAIMS_CONTRACT'and a['prediction_pass']is None
bad=q+'/badwindow_config.json';c=io.read(positivewindowconfig)
for role in ['A','B']:c['sources'][role]['spec']['source_SHA256']='0'*64
io.write(bad,c);a=run('window',bad,q+'/badwindow',q+'/badwindow_audit.json',synthetic=True);assert a['P1']=='NOT_READY_WINDOW_CONTRACT';v=unavailable_final(q+'/badwindow_audit.json',q+'/badwindow_final.json');assert v['P0']=='PASS_SCOPED_PROVENANCE'and v['prediction_pass']is None and not v['claims_stage_executed']
controls=[]
for phase,config in [('window',positivewindowconfig),('claims',positiveconfig)]:
 for role in ['A','B']:
  for kind in ['failure','missing','deadline']:
   root=q+'/control_'+phase+'_'+role+'_'+kind;dest=root+'_final.json';a=run(phase,config,root,dest,synthetic=True,fault_role=role,fault_kind=kind);assert a['P0']=='PARTIAL_REQUIRED_'+phase.upper()+'_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];controls.append(dict(phase=phase,role=role,kind=kind,final=dest))
flowrefusals=[]
for name,change in [('windowhash',lambda c:c.update(window_audit_SHA256='0'*64)),('returnhash',lambda c:c.update(reading_return_SHA256='0'*64)),('swappedframes',lambda c:c['frame_paths'].update(A=c['frame_paths']['B']))]:
 c=io.read(positiveconfig);change(c);path=q+'/flow_'+name+'.json';io.write(path,c)
 try:validate_claim_flow(path)
 except(AssertionError,ValueError):flowrefusals.append(name)
 else:raise AssertionError(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',window_cases=windowcases,claim_cases=claimcases,fresh_whole_builder_claim_final_entries=entries,unavailable_window_final=q+'/badwindow_final.json',real_actor_partial_controls_BOTH_positions_BOTH_phases=controls,flow_refusals=flowrefusals,all_owned_children_ended=True,owned_only=True,no_actual_source_window_or_human_reading=True))
print('E952 independent construction/claim gates/shared fullflow and BOTHpositions BOTHphases PASS; no actualsource.')
