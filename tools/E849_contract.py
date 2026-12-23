import re
from urllib.parse import urlsplit
from tools.E781_contract import strict_json
from tools.E844_io import scalar
TOKEN=re.compile(r'''https?://[^\s<>{}"'`\\()\[\]]*''')
def classes(url):
 try:p=urlsplit(url);host=p.hostname
 except ValueError:return []
 if p.scheme not in ['http','https'] or not host:return []
 out=[];path=p.path.casefold()
 if path.endswith(('.jpg','.jpeg','.png','.gif','.webp','.tif','.tiff')):out.append('IMAGE_ASSET')
 if '/figure/'in path or '/figures/'in path:out.append('FIGURE_PAGE')
 if any(k in url for k in ['21798859','mcr182','283714']):out.append('THIS_ARTICLE_IDENTITY')
 if host in ['ncbi.nlm.nih.gov','www.ncbi.nlm.nih.gov','pmc.ncbi.nlm.nih.gov'] and ('/pmc/articles/'in p.path or '/articles/PMC'in p.path):out.append('PMC_PAGE')
 return out
def inspect(raw):
 def fail(reason):return dict(ready=False,reason=reason,rows=None)
 if len(raw)>4194304:return fail('INPUT_CAP')
 try:root=scalar(strict_json(raw))
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return fail('STRICT_JSON')
 rows=[];seen={};nodes=0;strings=0;tokens=0
 def walk(v,path,depth):
  nonlocal nodes,strings,tokens
  nodes+=1
  if nodes>1000000 or depth>64:raise ValueError('TRAVERSAL_CAP')
  if type(v)is dict:
   for k,x in v.items():walk(x,path+'/'+k.replace('~','~0').replace('/','~1'),depth+1)
  elif type(v)is list:
   for i,x in enumerate(v):walk(x,path+'/'+str(i),depth+1)
  elif type(v)is str:
   strings+=1
   for m in TOKEN.finditer(v):
    tokens+=1;url=m.group();kind=classes(url)
    if not kind:continue
    if len(url)>2048:raise ValueError('CANDIDATE_URL_CAP')
    if len(rows)>=64:raise ValueError('CANDIDATE_COUNT_CAP')
    i=len(rows);rows.append(dict(index=i,JSONpointer=path,start=m.start(),end=m.end(),literal=url,classes=kind,context_before=v[max(0,m.start()-40):m.start()],context_after=v[m.end():m.end()+40],same_literal_prior_occurrence=seen.get(url)));seen.setdefault(url,i)
 try:walk(root,'',0)
 except ValueError as e:return fail(str(e))
 return dict(ready=True,reason='RETAINED_LITERAL_LINKS_ONLY',rows=rows,nodes=nodes,strings=strings,literal_URL_tokens=tokens,qualifying_occurrences=len(rows),unique_qualifying_literals=len(seen),image_or_figure_locator_present=any('IMAGE_ASSET'in r['classes'] or 'FIGURE_PAGE'in r['classes'] for r in rows),original_manuscript_frame_identity_and_pixelhash_established=False,links_unfollowed_and_unverified=True,source_is_exposed_managed_representation_not_original_HTTP_or_independent_witness=True)
