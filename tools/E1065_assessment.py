"""Mechanical metadata-anchor/pointer checks; not independent human interpretation."""
import re,urllib.parse
HOSTS=('bl.uk','www.bl.uk','iiif.bl.uk','gallica.bnf.fr')
def literal(text,value):
 left=set('"\x27([{<`,');right=set('"\x27)]}>`,');start=0
 while True:
  at=text.find(value,start)
  if at<0:return False
  end=at+len(value);start=at+1
  if(at==0 or text[at-1].isspace()or text[at-1]in left)and(end==len(text)or text[end].isspace()or text[end]in right):return True
def check(a,source,raised=False):
 assert type(a)is dict and set(a)=={'flags','primary','selected_URL','anchors','explanation','semantic_observers','source_identity','usable_metadata_window'}
 flags=a['flags'];assert type(flags)is dict and set(flags)=={'identity','record_specific_digital_pointer'}and all(v is None or type(v)is bool for v in flags.values());expected=False if any(v is False for v in flags.values())else True if all(v is True for v in flags.values())else None;assert a['primary']is expected
 assert a['source_identity']=='CATALOGUE_ASSERTIONS_ONLY'and type(a['semantic_observers'])is int and a['semantic_observers']==1 and type(a['usable_metadata_window'])is bool and type(a['explanation'])is str and 0<len(a['explanation'])<=2400
 anchors=a['anchors'];assert type(anchors)is dict and set(anchors)=={'identity','pointer_context'}and all(v is None or type(v)is str and 0<len(v)<=240 for v in anchors.values());assert sum(len(v.split())for v in anchors.values()if v is not None)<=25
 def texts(v):
  if type(v)is str:yield v
  elif type(v)is list:
   for x in v:yield from texts(x)
  elif type(v)is dict:
   for x in v.values():yield from texts(x)
 strings=list(texts(source))
 for anchor in anchors.values():
  if anchor is not None:assert any(anchor in t for t in strings)
 if flags['identity']is True:assert anchors['identity']is not None and re.search(r'21164|21[,. ]164',anchors['identity'])and a['usable_metadata_window']
 if flags['record_specific_digital_pointer']is True:assert flags['identity']is True and anchors['pointer_context']is not None
 if a['primary']is True:
  url=a['selected_URL'];assert type(url)is str and 0<len(url)<=4096 and url.startswith('https://')and not any(c.isspace()or c in'"<>`\\'for c in url);u=urllib.parse.urlsplit(url);assert u.netloc in HOSTS and u.username is None and u.password is None and u.port is None and u.path not in ['', '/', '/manuscripts','/manuscripts/','/manifest','/manifest/']
  if u.path in ['/uv','/uv/','/viewer','/viewer/']:assert re.search(r'(?:^|[?&#])(?:manifest|ref|id)=[^&#]+',u.query+'#'+u.fragment)
  assert any(literal(t,url)for t in strings)
 else:assert a['selected_URL']is None
 if not a['usable_metadata_window']or raised or(type(source)is dict and source.get('isError')is True):assert all(v is None for v in flags.values())and a['primary']is None and all(v is None for v in anchors.values())
 return dict(mechanical_check='PASS',primary=a['primary'],semantic_observers=1,semantic_independent_verification=False,first_semantic_candidate_order_not_independently_checked=True,origin_record_version_or_HTTP_bytes='NOT_VERIFIED',digital_resource_type_contents_availability='UNREAD_UNVERIFIED',pointer_scope='RETURNED_METADATA_WINDOWS_ONLY')
