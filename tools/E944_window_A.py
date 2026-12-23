import hashlib,re
def build(raw,spec,outline):
 if type(raw)is not bytes or len(raw)>80000 or type(spec)is not dict or type(outline)is not dict:raise ValueError('types')
 role=spec.get('role');path=spec.get('source_path');digest=spec.get('source_SHA256')
 if role not in ['A','B']or outline.get('role')!=role or type(path)is not str or not 0<len(path)<=1024 or path.startswith('/')or any(x in path for x in ['..','\\',':'])or type(digest)is not str or re.fullmatch('[0-9a-f]{64}',digest)is None or hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('role/path/hash')
 text=raw.decode('utf8','strict')
 if len(text)>20000 or any(0xd800<=ord(c)<=0xdfff for c in text):raise ValueError('text')
 for k in ['source_page_text_scalars','start_after_heading','end_at_page3_EOF','selected_section_scalars']:
  if type(spec.get(k))is not int:raise ValueError('integer')
 lo=spec['start_after_heading'];hi=spec['end_at_page3_EOF'];asserted=spec['source_page_text_scalars']
 boundary=spec.get('next_section_boundary')
 if type(boundary)is not dict or type(boundary.get('PDF_page'))is not int or type(boundary.get('start'))is not int:raise ValueError('typed boundary')
 if not 0<=lo<hi==len(text)==asserted or hi-lo!=spec['selected_section_scalars']or hi-lo>4096 or spec.get('next_section_boundary')!=dict(PDF_page=4,Roman='IV',start=0):raise ValueError('bounds')
 rows=outline.get('headings');counts=outline.get('page_counts')
 if type(rows)is not list or type(counts)is not list:raise ValueError('outline')
 a=[x for x in rows if type(x)is dict and x.get('PDF_page')==3 and x.get('Roman')=='III'and x.get('derived_title')=='evaluationmeasures'];b=[x for x in rows if type(x)is dict and x.get('PDF_page')==4 and x.get('Roman')=='IV'];c=[x for x in counts if type(x)is dict and x.get('PDF_page')==3]
 if len(a)!=1 or len(b)!=1 or len(c)!=1:raise ValueError('unique')
 a=a[0];b=b[0];c=c[0]
 if any(type(x)is not int for x in [a.get('PDF_page'),a.get('start'),a.get('end'),b.get('PDF_page'),b.get('start'),c.get('PDF_page'),c.get('text_scalars')])or not 0<=a['start']<a['end']==lo or b['start']!=0 or c['text_scalars']!=hi:raise ValueError('headingbounds')
 literal=a.get('raw_line')
 if type(literal)is not str or len(literal)!=a['end']-a['start']or text.find(literal,a['start'],a['end'])!=a['start']:raise ValueError('headingliteral')
 window=text[lo:hi]
 return dict(role=role,source_path=path,source_SHA256=digest,source_page_text_scalars=len(text),start=lo,end=hi,window_scalars=len(window),window_UTF8_SHA256=hashlib.sha256(window.encode()).hexdigest(),window=window,physical_PDF_page=3,next_section_boundary=dict(PDF_page=4,Roman='IV',start=0),no_page4_body_used=True)
