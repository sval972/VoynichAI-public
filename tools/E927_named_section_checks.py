from tools import E927_io as io
from tools.E927_sections import section as A
from tools.E927_sections_reference import section as B
from tools.E927_claims import check as C,TITLE
from tools.E927_claims_reference import check as D
from tools.E844_io import WORKER
def qualify(root,call,actor,empty):
 cases=[]
 def sectioncase(name,text,count,start=None,end=None):
  a=A(text);assert a==B(text)and a['main5_count']==count,name
  assert a['body_span']==(dict(start=start,end=end)if start is not None else None),name;cases.append(name)
 sectioncase('plain','## 5 Setup\nBODY',1,11,15)
 s='L12: ## 5 Setup\nBODY\nL13: ## 6 Results\nTAIL';sectioncase('prefix_and_next',s,1,s.index('BODY'),s.index('L13:'))
 for name,header in [('tab','##\t5\tSetup\n'),('NBSP','##\u00a05\u00a0Setup\n'),('CRLF','## 5 Setup\r\n'),('prefix_no_space','L12:## 5 Setup\n'),('emptytitle','## 5\n')]:sectioncase(name,header+'BODY',1,len(header),len(header)+4)
 for name,text in [('missing','No main heading'),('decimal','## 5.1 Other\nBODY'),('fifty','## 50 Other\nBODY'),('zero_five','## 05 Other\nBODY'),('subheading','### 5 Other\nBODY'),('indent',' ## 5 Other\nBODY'),('inline','Mention ## 5 Other\nBODY'),('unterminated','## 5 Setup'),('badlineprefix','Lx: ## 5 Setup\nBODY'),('unicode_number','## \u0665 Setup\nBODY'),('Unicode_separator_not_LF','Ignored\u2028## 5 Setup\nBODY'),('internal_CR_not_CRLF','## 5 Setup\rExtra\nBODY')]:sectioncase(name,text,0)
 sectioncase('ambiguous','## 5 One\nBODY\n## 5 Two\nMORE',2)
 # Exact span filtering, including claims that would otherwise pass document-wide.
 gt='Black labels mean reference ink';tr='Training partition';fresh=[]
 variants=[('missing',TITLE+'\n'+gt+'. '+tr+'.',None,None),('ambiguous',TITLE+'\n## 5 One\n'+gt+'. '+tr+'.\n## 5 Two\nMore',None,None),
  ('outside',TITLE+'\n'+gt+'. '+tr+'.\n## 5 Setup\nNo labels established.',False,False),('after_next',TITLE+'\n## 5 Setup\nNo labels established.\n## 6 Results\n'+gt+'. '+tr+'.',False,False)]
 for name,text,pred,train in variants:
  c={**empty,'claims':[]}
  for field,q,abstraction in [('IDENTITY',TITLE,'UNKNOWN'),('GT_DEFINITION',gt,'INK_PIXELS'),('ROLE_TRAIN',tr,'UNKNOWN')]:
   start=text.index(q);c['claims'].append(dict(field=field,scope='SELECTED_STUDY',resource_context='Owned scoped study',literal=q,start=start,end=start+len(q),interpretation='Owned synthetic assertion only.',confidence='HIGH',abstraction=abstraction))
  x=C(c,text);assert x==D(c,text)and x['prediction_pass']is pred and x['secondary_TRAIN_prediction_pass']is train,name
  if name in ['outside','after_next']:assert x['outside_section_GT_or_TRAIN_indices']==[1,2]
  source=root+'/section_'+name+'_source.json';io.write(source,dict(index=0,call_args=call,started_utc='2026-10-20T00:00:00Z',finished_utc='2026-10-20T00:00:01Z',return_value=text,tool_raised=False))
  audit=root+'/section_'+name+'_window_audit.json';out=root+'/section_'+name+'_window_run';actor([WORKER,'-I','-S','-B','-X','utf8','tools/E927_window_driver.py',source,out,audit],root+'/section_'+name+'_window_driver')
  claims=root+'/section_'+name+'_claims.json';io.write(claims,c);dest=root+'/section_'+name+'_final_audit.json';out=root+'/section_'+name+'_final_run';actor([WORKER,'-I','-S','-B','-X','utf8','tools/E927_final_driver.py',audit,claims,out,dest],root+'/section_'+name+'_final_driver')
  a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is pred and a['secondary_TRAIN_prediction_pass']is train and a['all_owned_children_ended'];fresh.append(name)
 # A whole quote crossing the next main heading cannot qualify, even if its start is inside5.
 text=TITLE+'\n## 5 Setup\nBlack labels\n## 6 Results\nmean ink.';q='Black labels\n## 6 Results\nmean ink';s=text.index(q)
 c={**empty,'claims':[dict(field='IDENTITY',scope='SELECTED_STUDY',resource_context='Owned title',literal=TITLE,start=0,end=len(TITLE),interpretation='Owned title',confidence='HIGH',abstraction='UNKNOWN'),dict(field='GT_DEFINITION',scope='SELECTED_STUDY',resource_context='Owned labels',literal=q,start=s,end=s+len(q),interpretation='Owned range-only test, not semantics.',confidence='HIGH',abstraction='INK_PIXELS')]}
 v=C(c,text);assert v==D(c,text)and v['prediction_pass']is False and v['outside_section_GT_or_TRAIN_indices']==[1];cases.append('whole_quote_crosses_next_heading')
 return dict(named_section_cases=cases,fresh_named_section_final_entries=fresh,whole_span_section5_only_qualified=True,missing_and_ambiguous_section_null_qualified=True)
