"""A named-anchor/context interpretation, independent of generic release-keywords."""
from urllib.parse import urljoin,urlsplit
from html import unescape
import re,ipaddress
from tools.E916_seed import URL
def analyze(m):
 rows=m['blocks'];claims=[]
 for row in rows:
  if row['kind']!='a'or row['text'].casefold()!='icdar2017 competition paper':continue
  if len(claims)>=16:raise ValueError('named anchor cap')
  headings=[h for h in rows if h['index']<row['index']and h['kind']in ['h1','h2','h3','h4']]
  h=headings[-1]if headings else None;context=bool(h is not None and h['complete']and h['text'].casefold()=='more information')
  raw=row['raw_href'];resolved=None;public=None
  if not row['complete']:why='NAMED_ANCHOR_INCOMPLETE'
  elif not context:why='NO_COMPLETE_MORE_INFORMATION_CONTEXT'
  elif raw is None or len(raw)>2048:why='HREF_MISSING_OR_OVER_CAP'
  elif not raw.strip()or raw.strip().startswith('#'):why='EMPTY_OR_FRAGMENT_ONLY'
  else:
   resolved=urljoin(URL,unescape(raw));why='UNQUALIFIED_STATIC_DESTINATION'
   try:
    p=urlsplit(resolved);host=p.hostname
    normal=host is not None and host.isascii()and '.'in host and p.username is None and p.password is None and ':'not in p.netloc and not p.query and not p.fragment and '?'not in resolved and '#'not in resolved
    normal=normal and '?'not in unescape(raw)and '#'not in unescape(raw)
    normal=normal and all(re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',label)for label in host.split('.'))
    if normal:
     try:ipaddress.ip_address(host);normal=False
     except ValueError:pass
    if normal and p.scheme in ['http','https']:public=resolved
    if normal and p.scheme=='http':why='INSECURE_HTTP_NOT_UPGRADED'
    elif normal and p.scheme=='https':
     why='CLOSED_WEBSITE_ROUTE_INELIGIBLE'if host=='diuf.unifr.ch'and p.path.rstrip('/')in ['/main/hisdoc/diva-hisdb','/main/hisdoc/diva-hisdb.html']else'ELIGIBLE_NAMED_STATIC_POINTER_ONLY'
   except (ValueError,TypeError):pass
  claims.append(dict(block_index=row['index'],context_heading_index=h['index']if h else None,
   context_complete=bool(h is not None and h['complete']),context_text=h['text']if h else None,
   has_methods_context=context,anchor_complete=row['complete'],raw_href=raw,resolved_URL=resolved,
   public_static_URL_for_display=public,eligible=why=='ELIGIBLE_NAMED_STATIC_POINTER_ONLY',reason=why))
 candidates=[c for c in claims if c['anchor_complete']and c['has_methods_context']];first=candidates[0]if candidates else None
 targets=[]
 for c in candidates:
  if c['resolved_URL']not in targets:targets.append(c['resolved_URL'])
 prediction=bool(m['identity_block_indices'])and first is not None and first['eligible']and len(targets)==1
 return dict(named_anchor_claims=claims,methods_context_candidates=candidates,first_context_candidate=first,
  unique_context_resolved_URLs=targets,ambiguous_context_targets=len(targets)>1,named_prediction_pass=bool(prediction),
  selected_named_pointer=first if prediction else None,first_candidate_before_eligibility=True,
  source_order_context_not_visual_DOM_or_verified_annotations=True)
