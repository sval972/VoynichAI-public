import hashlib
def build(raw,spec,outline):
 if type(raw)!=bytes or len(raw)>80000 or type(spec)!=dict or type(outline)!=dict:raise ValueError('types')
 role=spec.get('role');path=spec.get('source_path');h=spec.get('source_SHA256')
 if role not in ('A','B')or outline.get('role')!=role or type(path)!=str or not 1<=len(path)<=1024 or path[:1]=='/'or '..'in path or '\\'in path or ':'in path:raise ValueError('rolepath')
 if type(h)!=str or len(h)!=64 or any(c not in '0123456789abcdef'for c in h)or hashlib.sha256(raw).hexdigest()!=h:raise ValueError('hash')
 text=raw.decode('utf8');n=0
 for ch in text:
  n+=1
  if 55296<=ord(ch)<=57343:raise ValueError('scalar')
 if n>20000:raise ValueError('cap')
 for k in ('source_page_text_scalars','start_after_heading','end_before_next_heading','selected_section_scalars'):
  if type(spec.get(k))!=int:raise ValueError('typedbounds')
 lo=spec['start_after_heading'];hi=spec['end_before_next_heading'];nextbound=spec.get('next_section_boundary')
 if type(nextbound)!=dict or type(nextbound.get('PDF_page'))!=int or type(nextbound.get('start'))!=int or nextbound!={'PDF_page':1,'Roman':'II','start':hi}:raise ValueError('nextbound')
 if lo<0 or hi<=lo or hi>=n or spec['source_page_text_scalars']!=n or spec['selected_section_scalars']!=hi-lo or hi-lo>4096:raise ValueError('range')
 if type(outline.get('headings'))!=list or type(outline.get('page_counts'))!=list:raise ValueError('outline')
 first=[];following=[];counts=[]
 for x in outline['headings']:
  if type(x)!=dict:continue
  if x.get('PDF_page')==1 and x.get('Roman')=='I'and x.get('derived_title')=='introduction':first.append(x)
  if x.get('PDF_page')==1 and x.get('Roman')=='II'and x.get('derived_title')=='methodsandparticipants':following.append(x)
 for x in outline['page_counts']:
  if type(x)==dict and x.get('PDF_page')==1:counts.append(x)
 if len(first)!=1 or len(following)!=1 or len(counts)!=1:raise ValueError('ambiguous')
 a,b,c=first[0],following[0],counts[0]
 for v in (a.get('PDF_page'),a.get('start'),a.get('end'),b.get('PDF_page'),b.get('start'),b.get('end'),c.get('PDF_page'),c.get('text_scalars')):
  if type(v)!=int:raise ValueError('integers')
 if a['start']<0 or a['end']<=a['start']or a['end']!=lo or b['start']!=hi or b['end']<=hi or b['end']>n or c['text_scalars']!=n:raise ValueError('metadata')
 for row in (a,b):
  literal=row.get('raw_line')
  if type(literal)!=str or len(literal)!=row['end']-row['start']:raise ValueError('literal')
  for i,ch in enumerate(literal):
   if text[row['start']+i]!=ch:raise ValueError('scalar match')
 chars=[]
 for i,ch in enumerate(text):
  if lo<=i<hi:chars.append(ch)
 window=''.join(chars)
 return dict(role=role,source_path=path,source_SHA256=h,source_page_text_scalars=n,start=lo,end=hi,window_scalars=len(window),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),window=window,physical_PDF_page=1,next_section_boundary=dict(PDF_page=1,Roman='II',start=hi),full_cached_page_buffer_revalidated=True,no_other_section_body_selected=True)
