"""B separately written context walk and URL classification; no producer import."""
import html,ipaddress,re
from urllib.parse import urljoin,urlsplit
from tools.E916_seed import URL
def analyze(metadata):
 previous_heading=None;found=[]
 for item in metadata['blocks']:
  if item['kind']in ('h1','h2','h3','h4'):previous_heading=item
  if item['kind']!='a'or item['text'].casefold()!='icdar2017 competition paper':continue
  if len(found)==16:raise ValueError('too many named anchors')
  heading=previous_heading;download=heading is not None and heading['complete']and heading['text'].casefold()=='more information'
  href=item['raw_href'];uri=None;visible=None
  if not item['complete']:reason='NAMED_ANCHOR_INCOMPLETE'
  elif not download:reason='NO_COMPLETE_MORE_INFORMATION_CONTEXT'
  elif href is None or len(href)>2048:reason='HREF_MISSING_OR_OVER_CAP'
  elif href.strip()==''or href.strip()[0]=='#':reason='EMPTY_OR_FRAGMENT_ONLY'
  else:
   uri=urljoin(URL,html.unescape(href));reason='UNQUALIFIED_STATIC_DESTINATION'
   try:
    parsed=urlsplit(uri);hostname=parsed.hostname
    allowed=hostname is not None and hostname.isascii()and hostname.count('.')>=1 and parsed.username is None and parsed.password is None and ':'not in parsed.netloc and parsed.query==parsed.fragment==''and '?'not in uri and '#'not in uri
    allowed=allowed and '?'not in html.unescape(href)and '#'not in html.unescape(href)
    if allowed:
     for label in hostname.split('.'):
      if re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',label)is None:allowed=False
     try:ipaddress.ip_address(hostname);allowed=False
     except ValueError:pass
    if allowed and parsed.scheme in ('http','https'):visible=uri
    if allowed:
     if parsed.scheme=='http':reason='INSECURE_HTTP_NOT_UPGRADED'
     elif parsed.scheme=='https':
      closed=hostname=='diuf.unifr.ch'and parsed.path.rstrip('/')in ['/main/hisdoc/diva-hisdb','/main/hisdoc/diva-hisdb.html']
      reason='CLOSED_WEBSITE_ROUTE_INELIGIBLE'if closed else'ELIGIBLE_NAMED_STATIC_POINTER_ONLY'
   except (ValueError,TypeError):pass
  found.append(dict(block_index=item['index'],context_heading_index=heading['index']if heading is not None else None,
   context_complete=bool(heading is not None and heading['complete']),context_text=heading['text']if heading is not None else None,
   has_methods_context=bool(download),anchor_complete=item['complete'],raw_href=href,resolved_URL=uri,
   public_static_URL_for_display=visible,eligible=reason=='ELIGIBLE_NAMED_STATIC_POINTER_ONLY',reason=reason))
 contexts=[c for c in found if c['has_methods_context']and c['anchor_complete']];unique=[]
 for claim in contexts:
  if claim['resolved_URL']not in unique:unique.append(claim['resolved_URL'])
 first=contexts[0]if contexts else None;okay=bool(metadata['identity_block_indices'])and bool(first is not None and first['eligible'])and len(unique)==1
 return dict(named_anchor_claims=found,methods_context_candidates=contexts,first_context_candidate=first,
  unique_context_resolved_URLs=unique,ambiguous_context_targets=len(unique)>1,named_prediction_pass=bool(okay),
  selected_named_pointer=first if okay else None,first_candidate_before_eligibility=True,
  source_order_context_not_visual_DOM_or_verified_annotations=True)
