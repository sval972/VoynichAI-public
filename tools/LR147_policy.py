import re
from urllib.parse import urlsplit,parse_qs
from tools.LR144_policy import tool_text,span
ARGS={'click':[{'ref_id':'turn62view0','id':8}],'response_length':'long'}
def plan(a):
 if a!=ARGS:raise ValueError('one literal recorded PDF click')
 return True
def safe(u):
 if type(u) is not str or any(ord(c)<=32 or ord(c)==127 for c in u) or '\\' in u:return False
 try:
  p=urlsplit(u);q=parse_qs(p.query,keep_blank_values=True,strict_parsing=True)
  return p.scheme=='https' and p.hostname=='books.google.com' and p.port in [None,443] and p.username is None and p.password is None and not p.fragment and p.path.startswith('/books/download/') and p.path.endswith('.pdf') and q.get('id')==['Vqz3NL3PXkwC'] and q.get('output')==['pdf']
 except ValueError:return False
def candidates(s):
 if type(s) is not str:return []
 # A colon followed by whitespace is the rendering's error separator, not URI data.
 return [dict(literal=m[0],start=m.start(),end=m.end()) for m in re.finditer(r'https://[^\s<>"†)]+?(?=:\s|[\s<>"†)]|$)',s) if safe(m[0])]
def decision(s):
 c=candidates(s);unique=list(dict.fromkeys(x['literal'] for x in c))
 return dict(candidate_occurrences=c,distinct_eligible_URIs=unique,pointer=unique[0] if len(unique)==1 else None,P1='LITERAL_PDF_POINTER_ONLY' if len(unique)==1 else 'NOT_READY',P2='SOURCE_NOT_ADMITTED',P3='OPERATIVE_RULES_NOT_READY')
