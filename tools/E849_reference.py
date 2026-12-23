from urllib.parse import urlsplit
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
def kinds(token):
 try:x=urlsplit(token);host=x.hostname
 except ValueError:return []
 if x.scheme not in ('http','https') or host is None or host=='':return []
 result=[];path=x.path.casefold()
 if any(path.endswith(s) for s in ('.jpg','.jpeg','.png','.gif','.webp','.tif','.tiff')):result.append('IMAGE_ASSET')
 if path.find('/figure/')>=0 or path.find('/figures/')>=0:result.append('FIGURE_PAGE')
 if token.find('21798859')>=0 or token.find('mcr182')>=0 or token.find('283714')>=0:result.append('THIS_ARTICLE_IDENTITY')
 if host in ('ncbi.nlm.nih.gov','www.ncbi.nlm.nih.gov','pmc.ncbi.nlm.nih.gov') and (x.path.find('/pmc/articles/')>=0 or x.path.find('/articles/PMC')>=0):result.append('PMC_PAGE')
 return result
def inspect(b):
 def fail(reason):return dict(ready=False,reason=reason,rows=None)
 if len(b)>4*1024*1024:return fail('INPUT_CAP')
 try:obj=check_scalars(decode(b))
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return fail('STRICT_JSON')
 rows=[];literals=[];nodes=0;strings=0;tokens=0;stack=[(obj,'',0)];delimiters=set('<>{}"\'`\\()[]')
 while stack:
  v,where,depth=stack.pop();nodes+=1
  if nodes>1000000 or depth>64:return fail('TRAVERSAL_CAP')
  if isinstance(v,dict):
   items=list(v.items())
   for key,val in reversed(items):stack.append((val,where+'/'+key.replace('~','~0').replace('/','~1'),depth+1))
  elif isinstance(v,list):
   for i in range(len(v)-1,-1,-1):stack.append((v[i],where+'/'+str(i),depth+1))
  elif isinstance(v,str):
   strings+=1;i=0
   while i<len(v):
    width=8 if v.startswith('https://',i) else 7 if v.startswith('http://',i) else 0
    if not width:i+=1;continue
    end=i+width
    while end<len(v) and not v[end].isspace() and v[end] not in delimiters:end+=1
    token=v[i:end];tokens+=1;which=kinds(token)
    if which:
     if len(token)>2048:return fail('CANDIDATE_URL_CAP')
     if len(rows)==64:return fail('CANDIDATE_COUNT_CAP')
     before=v[max(0,i-40):i];after=v[end:min(len(v),end+40)];previous=literals.index(token) if token in literals else None
     rows.append(dict(index=len(rows),JSONpointer=where,start=i,end=end,literal=token,classes=which,context_before=before,context_after=after,same_literal_prior_occurrence=previous));literals.append(token)
    i=end
 return dict(ready=True,reason='RETAINED_LITERAL_LINKS_ONLY',rows=rows,nodes=nodes,strings=strings,literal_URL_tokens=tokens,qualifying_occurrences=len(rows),unique_qualifying_literals=len(set(literals)),image_or_figure_locator_present=any(any(k in ('IMAGE_ASSET','FIGURE_PAGE') for k in row['classes']) for row in rows),original_manuscript_frame_identity_and_pixelhash_established=False,links_unfollowed_and_unverified=True,source_is_exposed_managed_representation_not_original_HTTP_or_independent_witness=True)
