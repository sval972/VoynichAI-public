from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
from tools.E937_claims import check as A
from tools.E937_claims_reference import check as B
from tools.E937_pipeline import extract
from tools.E937_verify import extraction
from tools.final_E937 import save
assert io.read(io.BASE+'/qualification.json')['status']=='PASS'
root=io.BASE+'/qualification/fullpath_controls';io.local(root).mkdir(exist_ok=False);source=root+'/owned.html';io.local(source).open('xb').write(b'<title>H-DIBCO 2016</title><p>Owned ink reference and training</p>')
text='DIBCO 2016 ink pixels training DIBCO 2019'
def row(field,literal,abstraction='UNKNOWN',scope='SELECTED_2016_RELEASE'):
 start=text.index(literal);return dict(field=field,literal=literal,start=start,end=start+len(literal),interpretation='Owned synthetic claim only.',confidence='HIGH',abstraction=abstraction,scope=scope)
base=dict(claims=[row('IDENTITY','DIBCO 2016'),row('GT_DEFINITION','ink pixels','INK_PIXELS'),row('ROLE_TRAIN','training')],observations=['Owned fixture only.'],inferences=[],unknowns=['No actual source semantics.'],public_native_example_observed=False)
claims=[]
for label,abstraction in [('ink_positive','INK_PIXELS'),('region_negative','LAYOUT_REGIONS'),('line_negative','TEXT_LINES'),('text_negative','TRANSCRIPTION'),('other_negative','OTHER'),('unknown_negative','UNKNOWN')]:
 c=copy.deepcopy(base);c['claims'][1]['abstraction']=abstraction;a=A(c,text);assert a==B(c,text)and a['prediction_pass']is(abstraction=='INK_PIXELS')and a['secondary_TRAIN_prediction_pass']is True
 p=root+'/'+label+'_final.json';out=save('HTML_METADATA_READY',text,c,{},p);assert out['prediction_pass']is(abstraction=='INK_PIXELS');claims.append(dict(name=label,final=p))
c=copy.deepcopy(base);c['claims'][0]=row('IDENTITY','DIBCO 2019');a=A(c,text);assert a==B(c,text)and a['prediction_pass']is False and a['secondary_TRAIN_prediction_pass']is False;out=save('HTML_METADATA_READY',text,c,{},root+'/wrong_year_final.json');assert out['prediction_pass']is False
wordcases=[]
for count,want in [(25,True),(26,False)]:
 t=' '.join(['word']*count);c=dict(claims=[dict(field='OTHER',scope='UNRESOLVED',literal=t,start=0,end=len(t),interpretation='Owned budget boundary.',confidence='HIGH',abstraction='UNKNOWN')],observations=[],inferences=[],unknowns=[],public_native_example_observed=False)
 for f in [A,B]:
  try:f(c,t);yes=True
  except ValueError:yes=False
  assert yes==want
 wordcases.append(dict(words=count,accepted=want))
controls=[]
for role in ['producer','reference']:
 for kind in ['failure','missing','deadline']:
  out=root+'/'+role+'_'+kind;actors=extract(source,out,synthetic=True,fault_role=role,fault_kind=kind);audit=extraction(source,out);assert audit['stage']=='PARTIAL_REQUIRED_EXTRACTION_ACTOR'and audit['metadata']is None and audit['all_owned_children_ended']
  for item in actors:
   t=io.read(item['terminal']);assert t['child_ended']
  dest=out+'_final.json';value=save(audit['stage'],'',None,{source:io.sha(source)},dest);assert value['P0']=='PARTIAL_REQUIRED_STAGE'and value['prediction_pass']is None;controls.append(dict(role=role,kind=kind,final=dest,all_owned_children_ended=True))
io.write(io.BASE+'/fullpath_qualification.json',dict(utc=io.now(),status='PASS',INK_only_claim_full_final_cases=claims,wrong_year_final=root+'/wrong_year_final.json',word_boundary_cases=wordcases,injected_real_process_partial_controls_BOTH_positions=controls,all_owned_children_ended=True,owned_only=True,network_requests=0,no_actual_source_request_or_reading=True))
print('E937 INK-only/year/quote-boundary and six fresh verified process-partial final paths PASS; no source.')
