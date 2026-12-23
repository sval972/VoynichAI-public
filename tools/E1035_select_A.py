import re,html
from urllib.parse import urljoin,urlsplit
from tools.E1035_request import URL
def select(blocks):
 anchors=[r for r in blocks if r['kind']=='a'];assert len(anchors)<=512
 identity=[r['index'] for r in blocks if r['kind']in ['title','h1','h2','h3'] and r['complete'] and r['text'].isascii() and r['text'].lower()=='uji pen characters (version 2)'];rows=[]
 for r in anchors:
  raw=r['raw_href'];resolved=None;reason='INCOMPLETE_OR_FIELD_CAP'
  if r['complete'] and len(r['text'])<=256 and type(raw)is str and len(raw)<=2048:
   if re.search(r'\bdownload\b',r['text'],re.I|re.ASCII) is None:reason='NO_DOWNLOAD_WORD'
   elif not raw.strip() or raw.strip().startswith('#'):reason='EMPTY_OR_FRAGMENT_ONLY'
   else:
    resolved=urljoin(URL,html.unescape(raw));reason='UNQUALIFIED_STATIC_BUNDLE'
    try:
     p=urlsplit(resolved)
     if all(0x21<=ord(c)<=0x7e for c in resolved) and p.scheme=='https' and p.hostname=='archive.ics.uci.edu' and p.port in [None,443] and p.username is p.password is None and not p.query and not p.fragment and p.path.lower().endswith('.zip'):reason='ELIGIBLE_SAME_ORIGIN_ZIP_LITERAL'
    except ValueError:pass
  rows.append(dict(block_index=r['index'],raw_href=raw,resolved_URL=resolved,eligible=reason=='ELIGIBLE_SAME_ORIGIN_ZIP_LITERAL',reason=reason))
 eligible=sorted({r['resolved_URL'] for r in rows if r['eligible']});return dict(identity_indices=identity,candidates=rows,distinct_eligible_literals=eligible,selected_literal=eligible[0] if len(eligible)==1 else None,primary=bool(identity) and len(eligible)==1)
