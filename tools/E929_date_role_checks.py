import copy
from tools import E929_io as io
from tools.E929_claims import TITLE,check as A
from tools.E929_claims_reference import check as B
from tools.E844_io import WORKER
def qualify(root,call,actor,empty):
 text=TITLE+'\nPublished 13 May 2010. Issue 2011. Catalogue 2010. Citation 2011.\nBlack labels mean reference ink. Training partition.'
 fields=['PUBLICATION_DATE','ISSUE_DATE','CATALOGUE_ISSUED_DATE','TITLE_YEAR','CITATION_YEAR'];cases=[];rows=[]
 def row(field,literal,marker='',grade='HIGH',abstraction='UNKNOWN'):
  start=text.index(literal,text.index(marker)if marker else 0)
  return dict(field=field,scope='SELECTED_STUDY',resource_context='Owned explicit '+field+' context',literal=literal,start=start,end=start+len(literal),interpretation='Owned synthetic date/annotation assertion, not source metadata.',confidence=grade,abstraction=abstraction)
 rows=[row('IDENTITY',TITLE),row('PUBLICATION_DATE','13 May 2010','Published'),row('ISSUE_DATE','2011','Issue'),row('CATALOGUE_ISSUED_DATE','2010','Catalogue'),row('TITLE_YEAR','2009'),row('CITATION_YEAR','2011','Citation','LOW')]
 dateonly={**empty,'claims':rows};withGT={**empty,'claims':rows+[row('GT_DEFINITION','Black labels mean reference ink',abstraction='INK_PIXELS'),row('ROLE_TRAIN','Training partition')]}
 for name,c,want,train in [('dateonly_not_GT_or_TRAIN',dateonly,False,False),('dates_plus_GT_and_TRAIN',withGT,True,True)]:
  v=A(c,text);assert v==B(c,text)and v['prediction_pass']is want and v['secondary_TRAIN_prediction_pass']is train;assert v['date_role_claim_indices']=={f:[i+1]for i,f in enumerate(fields)};cases.append(name)
 assert A(dateonly,text)['date_role_claim_indices']['CITATION_YEAR']==[5];cases.append('lowconfidence_date_preserved')
 c=copy.deepcopy(dateonly);c['claims'][1]['resource_context']='UNKNOWN';assert A(c,text)==B(c,text)and A(c,text)['date_role_claim_indices']['PUBLICATION_DATE']==[1];cases.append('unknown_date_context_retained_not_GT')
 c=copy.deepcopy(dateonly);c['claims'][1]['end']-=1
 for fn in [A,B]:
  try:fn(c,text)
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError('date span')
 cases.append('bad_date_span_refused')
 c=copy.deepcopy(dateonly);c['claims'].append(copy.deepcopy(c['claims'][1]))
 for fn in [A,B]:
  try:fn(c,text)
  except(ValueError,TypeError,KeyError):pass
  else:raise AssertionError('duplicate date')
 cases.append('duplicate_same_role_span_refused')
 # Equal year strings with different roles remain separate claims, not a merged date.
 assert rows[2]['literal']==rows[5]['literal']and rows[2]['start']!=rows[5]['start'];cases.append('equal_year_different_role_not_merged')
 fresh=[]
 for name,c,want in [('dateonly',dateonly,False),('dateplusGT',withGT,True)]:
  src=root+'/date_'+name+'_source.json';io.write(src,dict(index=0,call_args=call,started_utc='2026-10-20T00:00:00Z',finished_utc='2026-10-20T00:00:01Z',return_value=text,tool_raised=False))
  audit=root+'/date_'+name+'_window_audit.json';out=root+'/date_'+name+'_window_run';actor([WORKER,'-I','-S','-B','-X','utf8','tools/E929_window_driver.py',src,out,audit],root+'/date_'+name+'_window_driver')
  claims=root+'/date_'+name+'_claims.json';io.write(claims,c);dest=root+'/date_'+name+'_final_audit.json';out=root+'/date_'+name+'_final_run';actor([WORKER,'-I','-S','-B','-X','utf8','tools/E929_final_driver.py',audit,claims,out,dest],root+'/date_'+name+'_final_driver')
  v=io.read(dest);assert v['P0']=='PASS_SCOPED_PROVENANCE'and v['prediction_pass']is want and v['secondary_TRAIN_prediction_pass']is want and v['all_owned_children_ended']and v['analysis']['date_role_claim_indices']=={f:[i+1]for i,f in enumerate(fields)};fresh.append(name)
 return dict(date_role_cases=cases,fresh_date_role_final_entries=fresh,dates_never_qualify_annotation_or_TRAIN=True,date_roles_same_literal_not_merged=True)
