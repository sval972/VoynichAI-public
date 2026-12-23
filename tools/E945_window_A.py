import hashlib,re
def build(raw,spec,outline):
 if type(raw)is not bytes or len(raw)>80000 or type(spec)is not dict or type(outline)is not dict:raise ValueError('types')
 role=spec.get('role');path=spec.get('source_path');h=spec.get('source_SHA256')
 if role not in ['A','B']or outline.get('role')!=role or type(path)is not str or not 0<len(path)<=1024 or path.startswith('/')or any(x in path for x in ['..','\\',':'])or type(h)is not str or re.fullmatch('[0-9a-f]{64}',h)is None or hashlib.sha256(raw).hexdigest()!=h:raise ValueError('role/path/hash')
 text=raw.decode('utf8','strict')
 if len(text)>20000 or any(0xd800<=ord(c)<=0xdfff for c in text):raise ValueError('text')
 for key in ['source_page_text_scalars','start_after_heading','end_before_next_heading','selected_section_scalars']:
  if type(spec.get(key))is not int:raise ValueError('integer')
 lo=spec['start_after_heading'];hi=spec['end_before_next_heading'];boundary=spec.get('next_section_boundary')
 if type(boundary)is not dict or type(boundary.get('PDF_page'))is not int or type(boundary.get('start'))is not int or boundary!=dict(PDF_page=1,Roman='II',start=hi):raise ValueError('boundary')
 if not 0<=lo<hi<len(text)==spec['source_page_text_scalars']or hi-lo!=spec['selected_section_scalars']or hi-lo>4096:raise ValueError('bounds')
 rows=outline.get('headings');counts=outline.get('page_counts')
 if type(rows)is not list or type(counts)is not list:raise ValueError('outline')
 first=[x for x in rows if type(x)is dict and x.get('PDF_page')==1 and x.get('Roman')=='I'and x.get('derived_title')=='introduction'];nextrows=[x for x in rows if type(x)is dict and x.get('PDF_page')==1 and x.get('Roman')=='II'and x.get('derived_title')=='methodsandparticipants'];count=[x for x in counts if type(x)is dict and x.get('PDF_page')==1]
 if len(first)!=1 or len(nextrows)!=1 or len(count)!=1:raise ValueError('unique')
 a,b,c=first[0],nextrows[0],count[0]
 for value in [a.get('PDF_page'),a.get('start'),a.get('end'),b.get('PDF_page'),b.get('start'),b.get('end'),c.get('PDF_page'),c.get('text_scalars')]:
  if type(value)is not int:raise ValueError('headingtypes')
 if not 0<=a['start']<a['end']==lo<hi==b['start']<b['end']<=len(text)or c['text_scalars']!=len(text):raise ValueError('headingbounds')
 for row in [a,b]:
  literal=row.get('raw_line')
  if type(literal)is not str or len(literal)!=row['end']-row['start']or text.find(literal,row['start'],row['end'])!=row['start']:raise ValueError('literal')
 window=text[lo:hi]
 return dict(role=role,source_path=path,source_SHA256=h,source_page_text_scalars=len(text),start=lo,end=hi,window_scalars=len(window),window_UTF8_SHA256=hashlib.sha256(window.encode()).hexdigest(),window=window,physical_PDF_page=1,next_section_boundary=dict(PDF_page=1,Roman='II',start=hi),full_cached_page_buffer_revalidated=True,no_other_section_body_selected=True)
