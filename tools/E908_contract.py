import math,re
from decimal import Decimal
TOL=Decimal('0.0051');TITLE_TYPES=('Title','Title Page','TitlePage')
def geometry(v):
 if type(v)is not dict or type(v.get('page_count'))is not int or not 1<=v['page_count']<=2048 or type(v.get('pages'))is not list or len(v['pages'])!=v['page_count']:raise ValueError('complete bounded geometry')
 for i,p in enumerate(v['pages'],1):
  if type(p)is not dict or type(p.get('PDF_page'))is not int or p['PDF_page']!=i or type(p.get('rotation'))is not int or p['rotation']%90 or type(p.get('UserUnit'))not in [int,float] or p.get('UserUnit')!=1:raise ValueError('page/rotation/unit')
  for k in ['MediaBox','CropBox']:
   b=p.get(k)
   if type(b)is not list or len(b)!=4 or any(type(x)not in [int,float] or not math.isfinite(x) or abs(x)>10000 for x in b) or b[2]<=b[0] or b[3]<=b[1]:raise ValueError('finite bounded box')
 return True
def agree(a,b):
 try:
  geometry(a);geometry(b)
  if a['page_count']!=b['page_count']:return False
  for x,y in zip(a['pages'],b['pages']):
   if x['rotation']%360!=y['rotation']%360:return False
   for k in ['MediaBox','CropBox']:
    if any(abs(Decimal(str(v))-Decimal(str(w)))>TOL for v,w in zip(x[k],y[k])):return False
  return True
 except (ValueError,TypeError,KeyError,ArithmeticError):return False
def xml_metadata(raw):
 import xml.etree.ElementTree as ET
 from tools.E844_io import scalar
 if len(raw)>1048576:raise ValueError('XML cap')
 text=scalar(raw.decode('utf8',errors='strict'))
 if re.search(r'<!\s*(?:DOCTYPE|ENTITY)\b',text,re.I):raise ValueError('DTD/entity rejected')
 declaration=re.match(r'^\ufeff?\s*<\?xml\b([^?]*)\?>',text)
 if declaration:
  e=re.search(r'''encoding\s*=\s*['"]([^'"]+)['"]''',declaration[1])
  if e and e[1].casefold()not in ['utf-8','utf8']:raise ValueError('XML encoding')
 root=ET.fromstring(raw)
 if root.tag!='book':raise ValueError('root no namespace')
 nodes=0
 def walk(node,depth):
  nonlocal nodes
  nodes+=1
  if depth>64 or nodes>200000:raise ValueError('XML structure cap')
  for child in node:walk(child,depth+1)
 walk(root,0);data=root.findall('pageData')
 if len(data)!=1:raise ValueError('one pageData')
 pages=data[0].findall('page')
 if not 1<=len(pages)<=2048:raise ValueError('page count cap')
 rows=[]
 for i,p in enumerate(pages):
  leaf=p.attrib.get('leafNum');n=int(leaf) if type(leaf)is str and re.fullmatch('[0-9]{1,6}',leaf) else None;row=dict(XML_index=i,leafNum_attribute=leaf,leafNum_integer=n)
  for key in ['pageType','pageNumber']:
   row[key+'_occurrences']=[dict(simple_text_only=len(e)==0,value=(e.text or '') if len(e)==0 else None) for e in p.findall(key)]
  rows.append(row)
 return summarize_xml(rows,nodes)
def summarize_xml(rows,nodes):
 vals=[r['leafNum_integer'] for r in rows];freq={};unknown=0;titles=[]
 for r in rows:
  a=r['pageType_occurrences']
  if len(a)==1 and a[0]['simple_text_only']:
   value=a[0]['value']
   if len(value)>256:raise ValueError('metadata text cap')
   freq[value]=freq.get(value,0)+1
   if value in TITLE_TYPES:titles.append(r['XML_index'])
  else:unknown+=1
  for key in ['pageType_occurrences','pageNumber_occurrences']:
   for x in r[key]:
    if x['value']is not None and len(x['value'])>256:raise ValueError('metadata text cap')
 return dict(page_records=len(rows),element_nodes=nodes,rows=rows,numeric_leafNums_unique=all(n is not None for n in vals) and len(set(vals))==len(vals),numeric_leafNums_sourceorder_0_based=vals==list(range(len(rows))),pageType_frequencies=freq,unknown_nonunique_nested_or_missing_pageType=unknown,metadata_Title_like_XML_indices=titles if len(titles)<=16 else 'UNKNOWN_TITLE_LIST_LIMIT',Title_like_exact_values=list(TITLE_TYPES),parsed_XML_text_not_byte_verbatim=True,leaf_to_PDF_alignment='UNVERIFIED_REQUIRES_FIXED_PHYSICAL_PAGE_CHECK')
