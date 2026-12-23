import re,math
from decimal import Decimal
def probe(text):
 counts=re.findall(r'^Pages:\s+(\d+)\s*$',text,re.M);enc=re.findall(r'^Encrypted:\s+(.+)$',text,re.M)
 if len(counts)!=1 or len(enc)!=1 or enc[0].strip()!='no' or not 1<=int(counts[0])<=2048:raise ValueError('PDF probe unsupported/ambiguous/encrypted')
 return int(counts[0])
def pdfinfo(text,n):
 if type(n)!=int or not 1<=n<=2048 or probe(text)!=n:raise ValueError('count')
 rows=[];number=r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)'
 for i in range(1,n+1):
  prefix=r'(?:Page\s+1\s+)?' if n==1 else r'Page\s+'+str(i)+r'\s+'
  r=re.findall('^'+prefix+r'rot:\s+(-?\d+)\s*$',text,re.M)
  if len(r)!=1:raise ValueError('one rotation')
  row=dict(PDF_page=i,rotation=int(r[0]),UserUnit=1,rounded_box_tokens={})
  for key in ['MediaBox','CropBox']:
   found=re.findall('^'+prefix+key+r':\s+('+number+r')\s+('+number+r')\s+('+number+r')\s+('+number+r')\s*$',text,re.M)
   if len(found)!=1:raise ValueError('one box per page')
   row['rounded_box_tokens'][key]=list(found[0]);row[key]=[float(v) for v in found[0]]
  rows.append(row)
 return dict(page_count=n,pages=rows,no_page_text_or_pixels=True)
def geometry(v):
 if not isinstance(v,dict) or type(v.get('page_count'))!=int or not 0<v['page_count']<=2048 or not isinstance(v.get('pages'),list) or len(v['pages'])!=v['page_count']:return False
 for i,row in enumerate(v['pages']):
  if not isinstance(row,dict) or type(row.get('PDF_page'))!=int or row['PDF_page']!=i+1 or type(row.get('rotation'))!=int or row['rotation']%90 or type(row.get('UserUnit'))not in (int,float) or row.get('UserUnit')!=1:return False
  for key in ['MediaBox','CropBox']:
   b=row.get(key)
   if not isinstance(b,list) or len(b)!=4 or any(type(x)not in (int,float) or not math.isfinite(x) or abs(x)>10000 for x in b) or not b[0]<b[2] or not b[1]<b[3]:return False
 return True
def agree(a,b):
 if not geometry(a) or not geometry(b) or a['page_count']!=b['page_count']:return False
 for x,y in zip(a['pages'],b['pages']):
  if (x['rotation']-y['rotation'])%360:return False
  for key in ('MediaBox','CropBox'):
   if any(abs(Decimal(str(s))-Decimal(str(t)))>Decimal('0.0051') for s,t in zip(x[key],y[key])):return False
 return True
def xml_metadata(raw):
 from xml.dom import minidom,Node
 from tools.LR154_reference import check_scalars
 if len(raw)>1024*1024:raise ValueError('XML cap')
 text=check_scalars(raw.decode('utf-8',errors='strict'))
 if re.search(r'<!\s*(DOCTYPE|ENTITY)\b',text,flags=re.I):raise ValueError('DTD/entity rejected')
 doc=minidom.parseString(raw)
 if doc.encoding and doc.encoding.casefold()not in ('utf-8','utf8'):raise ValueError('encoding')
 root=doc.documentElement
 if root.tagName!='book' or root.namespaceURI not in (None,''):raise ValueError('root')
 elements=lambda node:[x for x in node.childNodes if x.nodeType==Node.ELEMENT_NODE]
 count=0;stack=[(root,0)]
 while stack:
  node,depth=stack.pop();count+=1
  if count>200000 or depth>64:raise ValueError('XML cap')
  stack.extend((x,depth+1) for x in elements(node))
 data=[x for x in elements(root) if x.tagName=='pageData' and not x.namespaceURI]
 if len(data)!=1:raise ValueError('pageData')
 pages=[x for x in elements(data[0]) if x.tagName=='page' and not x.namespaceURI]
 if not 1<=len(pages)<=2048:raise ValueError('pages')
 rows=[]
 for i,page in enumerate(pages):
  leaf=page.getAttribute('leafNum') if page.hasAttribute('leafNum') else None;integer=int(leaf) if isinstance(leaf,str) and 1<=len(leaf)<=6 and all(c in '0123456789' for c in leaf) else None;row=dict(XML_index=i,leafNum_attribute=leaf,leafNum_integer=integer)
  for key in ('pageType','pageNumber'):
   values=[]
   for child in elements(page):
    if child.tagName!=key or child.namespaceURI:continue
    simple=not elements(child);value=''.join(x.data for x in child.childNodes if x.nodeType in (Node.TEXT_NODE,Node.CDATA_SECTION_NODE)) if simple else None
    if value is not None and len(value)>256:raise ValueError('text cap')
    values.append(dict(simple_text_only=simple,value=value))
   row[key+'_occurrences']=values
  rows.append(row)
 values=[r['leafNum_integer'] for r in rows];freq={};unknown=0;titles=[];title_types=['Title','Title Page','TitlePage']
 for row in rows:
  types=row['pageType_occurrences']
  if len(types)==1 and types[0]['simple_text_only']:
   v=types[0]['value'];freq[v]=freq.get(v,0)+1
   if v in title_types:titles.append(row['XML_index'])
  else:unknown+=1
 return dict(page_records=len(rows),element_nodes=count,rows=rows,numeric_leafNums_unique=all(v is not None for v in values) and len(set(values))==len(values),numeric_leafNums_sourceorder_0_based=values==list(range(len(rows))),pageType_frequencies=freq,unknown_nonunique_nested_or_missing_pageType=unknown,metadata_Title_like_XML_indices=titles if len(titles)<=16 else 'UNKNOWN_TITLE_LIST_LIMIT',Title_like_exact_values=title_types,parsed_XML_text_not_byte_verbatim=True,leaf_to_PDF_alignment='UNVERIFIED_REQUIRES_FIXED_PHYSICAL_PAGE_CHECK')
