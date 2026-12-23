from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E943_io as io
from tools.E943_outline_A import project as A
from tools.E943_outline_B import project as B
from tools.E943_driver import run
for p in (R/'tools').glob('*E943*.py'):ast.parse(p.read_text('utf8'))
q=io.BASE+'/qualification';io.local(q).mkdir(parents=True,exist_ok=False);cases=[]
def case(name,pages,pred=False,refused=False):
 result=[]
 for f in [A,B]:
  try:v=f(pages);status='COMPLETE'
  except(ValueError,TypeError,UnicodeError,OverflowError,RecursionError):v=None;status='REFUSED'
  result.append((status,v))
 assert result[0]==result[1],name;assert(result[0][0]=='REFUSED')is refused,name
 if not refused:assert result[0][1]['prediction_pass']is pred,name
 cases.append(dict(name=name,status=result[0][0],prediction_pass=pred if not refused else None));return result[0][1]
def one(text):return [text,'','','','']
v=case('positive',one('I. INTRODUCTION\nII. DATASET\n'),True);assert v['selected_key']==dict(PDF_page=1,Roman='II',derived_title='dataset')
for roman in ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX']:case('roman_'+roman,one(roman+'. EVALUATION'),True)
for heading in [' I .\tGROUND TRUTH \n','\u00a0II.DATASET\u00a0','III. EVALUATION MEASURES','IV. EVALUATION (A/B & C), 12: METHODS-TEST'] :case('literal_'+repr(heading),one(heading),True)
for name,line in [('mixedcase','II. Dataset'),('noRoman','2. DATASET'),('invalidRoman','IIV. DATASET'),('XXI','XXI. DATASET'),('Roman_internalspace','I I. DATASET'),('lowerRoman','ii. DATASET'),('Unicode','II. DÁTASET'),('querypunct','II. DATASET?'),('underscore','II. DATA_SET'),('first_digit','II. 2 DATASET'),('semicolon','II. DATASET;'),('interiorNBSP','II.\u00a0DATASET'),('onechar','II. A')]:case(name,one(line))
case('no_keyword',one('I. INTRODUCTION\nII. METHODS'));case('empty',['']*5)
v=case('first_order',['I. EVALUATION','','II. DATASET','','V. GROUND TRUTH'],True);assert v['selected_key']['PDF_page']==1 and v['selected_occurrence_index']==0
v=case('repeated_alias',one('II. DATASET\nII. DATASET\n'),True);assert len(v['headings'])==2 and v['candidate_indices']==[0,1]
for separator in ['\n','\r','\r\n','\v','\f','\x1c','\x1d','\x1e','\x85','\u2028','\u2029']:
 v=case('lines_'+repr(separator),one('Owned'+separator+'II. DATASET'+separator),True);row=v['headings'][0];assert row['raw_line']=='II. DATASET'+separator and row['start']==len('Owned'+separator)
title='EVALUATION'+'A'*130;case('title140',one('XX. '+title),True);case('title141',one('XX. '+title+'A'))
case('trim160',one('XX.'+' '*17+title),True);case('trim161',one('XX.'+' '*18+title))
case('8perpage',one('I. EVALUATION\n'*8),True);case('9perpage',one('I. EVALUATION\n'*9),None,True)
case('12total',['I. EVALUATION\n'*8,'II. DATASET\n'*4,'','',''],True);case('13total',['I. EVALUATION\n'*8,'II. DATASET\n'*5,'','',''],None,True)
heading='I. EVALUATION\n';text='x'*(20000-len(heading)-1)+'\n'+heading;assert len(text)==20000;case('20000scalars',one(text),True);case('20001scalars',one(text+'x'),None,True)
for name,pages in [('surrogate',one('\ud800')),('nonstring',[0,'','','','']),('fourpages',['']*4),('sixpages',['']*6),('tuple',tuple(['']*5))]:case(name,pages,None,True)
entries=[];fixtures=[];positive=None
for mode,pred,p1 in [('positive',True,'SECTION_HEADING_POINTER_ONLY'),('negative',False,'NO_SECTION_HEADING_POINTER'),('many',None,'NOT_READY_PDF_OR_TEXT_CONTRACT'),('short',None,'NOT_READY_PDF_OR_TEXT_CONTRACT'),('encrypted',None,'NOT_READY_PDF_OR_TEXT_CONTRACT')]:
 path=q+'/'+mode+'.pdf';t=io.owned([io.BUNDLED,'-I','-B','-X','utf8','tools/E943_owned_fixture.py',mode,path],q+'/make_'+mode,20);io.write(q+'/make_'+mode+'_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];fixtures.append(path)
 out=q+'/run_'+mode;dest=out+'_final.json';a=run(path,out,dest,synthetic=True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==p1 and a['prediction_pass']is pred and a['all_owned_children_ended'],(mode,a['P0'],a['P1']);entries.append(dict(name=mode,final=dest))
 if mode=='positive':positive=path
path=q+'/invalid.bin';io.local(path).open('xb').write(b'OWNED INVALID PDF');a=run(path,q+'/run_invalid',q+'/invalid_final.json',synthetic=True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='NOT_READY_PDF_OR_TEXT_CONTRACT'and a['prediction_pass']is None;entries.append(dict(name='invalid',final=q+'/invalid_final.json'))
controls=[]
for role in ['A','B']:
 for kind in ['failure','missing','deadline']:
  out=q+'/control_'+role+'_'+kind;dest=out+'_final.json';a=run(positive,out,dest,synthetic=True,fault_role=role,fault_kind=kind);assert a['P0']=='PARTIAL_REQUIRED_OUTLINE_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];controls.append(dict(role=role,kind=kind,final=dest))
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',pure_cases=cases,owned_PDF_fixtures=fixtures,fresh_full_final_entries=entries,real_actor_partial_controls_BOTH_positions=controls,all_owned_children_ended=True,no_network_or_actual_PDF_processing=True,owned_only=True))
print('E943 independent heading rules and both PDF backends/fullfinal/processpositions PASS; no actual source.')
