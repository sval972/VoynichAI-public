"""Strict JSON/regex metadata interpretation; no reference imports."""
import json,re
TARGET='Cipher Key Instructions in Early Modern Europe: Analysis and Text Edition'
def normalize(raw):
 if type(raw)is not bytes or len(raw)>2**20:raise ValueError('entity cap')
 def pairs(rows):
  d={}
  for k,v in rows:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 def bad(x):raise ValueError('nonfinite')
 x=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=bad)
 def unicode_ok(v):
  if type(v)is str:
   if any(0xd800<=ord(c)<=0xdfff for c in v):raise ValueError('surrogate')
  elif type(v)is list:
   for a in v:unicode_ok(a)
  elif type(v)is dict:
   for k,a in v.items():unicode_ok(k);unicode_ok(a)
 unicode_ok(x)
 if type(x)is not dict or x.get('status')!='ok'or x.get('message-type')!='work-list'or type(x.get('message'))is not dict:raise ValueError('root')
 m=x['message'];total=m.get('total-results');items=m.get('items')
 if type(total)is not int or total<0 or type(items)is not list or len(items)>3 or total<len(items):raise ValueError('items/count')
 def canon(s):return re.sub(r'[ \t\r\n\f\v]+',' ',s.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))).strip(' \t\r\n\f\v')
 rows=[];selected=None;wanted=canon(TARGET)
 for i,v in enumerate(items):
  if type(v)is not dict or not set(v)<={'DOI','title','URL','link','type','issued'}:raise ValueError('unrequested item fields')
  doi,title,url,links,kind,issued=[v.get(k)for k in ['DOI','title','URL','link','type','issued']]
  for value,cap in [(doi,200),(url,1024),(kind,128)]:
   if value is not None and(type(value)is not str or len(value)>cap):raise ValueError('scalar metadata')
  if doi is not None and any(not 33<=ord(c)<=126 for c in doi):raise ValueError('DOI ASCII')
  if title is not None and(type(title)is not list or len(title)>3 or any(type(t)is not str for t in title)or sum(map(len,title))>512):raise ValueError('title')
  if issued is not None:
   if type(issued)is not dict or set(issued)!={'date-parts'}:raise ValueError('issued object')
   d=issued['date-parts']
   if type(d)is not list or len(d)!=1 or type(d[0])is not list or not 1<=len(d[0])<=3 or any(type(n)is not int or not 0<=n<=9999 for n in d[0]):raise ValueError('date')
  if links is not None:
   if type(links)is not list or len(links)>8:raise ValueError('link cap')
   for link in links:
    if type(link)is not dict or not set(link)<={'URL','content-type','content-version','intended-application'}:raise ValueError('link schema')
    for key,value in link.items():
     if value is not None and(type(value)is not str or len(value)>(1024 if key=='URL'else 128)):raise ValueError('link value')
  match=title is not None and any(canon(t)==wanted for t in title);valid=doi is not None and re.fullmatch(r'10[.][0-9]{4,9}/[A-Za-z0-9._;()/:+\-]{1,160}',doi)is not None
  rows.append(dict(index=i,field_presence=sorted(v),DOI=doi,titles=title,reported_URL=url,reported_links=links,type=kind,issued=issued,derived_title_match=match,DOI_grammar_valid=valid))
  if selected is None and match and valid:selected=i
 sd=rows[selected]['DOI']if selected is not None else None
 return dict(total_results=total,returned_records=len(rows),records=rows,selected_record_index=selected,selected_DOI=sd,derived_resolver_URL='https://doi.org/'+sd if sd is not None else None,derived_URL_not_observed_publisher_or_work_authentication=True,prediction_pass=selected is not None,P1='EXACT_TITLE_DOI_CATALOGUE_LEAD_ONLY'if selected is not None else'NO_EXACT_TITLE_DOI_IN_FIXED_CATALOGUE')

def inspect_packet(path):
 from tools import E973_io as io
 from tools.E973_packet import load
 from tools.E973_headers_A import decide
 p,root=load(path);d=decide(p['response_status'],p['header_pairs'])
 if d!=p['header_decision']:raise ValueError('header decision')
 base={k:p[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type']};base['header_decision']=d
 if p['source_status']!='COMPLETE_ENTITY'or p['response_url']!=p['url']or d['status']!='HEADER_READY':return dict(**base,catalogue=None,prediction_pass=None,P1='UNASSESSED_CATALOGUE_SOURCE')
 n=normalize((root/'entity.bin').read_bytes());return dict(**base,catalogue=n,prediction_pass=n['prediction_pass'],P1=n['P1'])
