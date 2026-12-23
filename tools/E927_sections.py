"""Regex header list and section body bounds; no source retrieval."""
import re
PATTERN=re.compile(r'(?m)^(?:L[0-9]+:[ \t\u00a0]*)?##[ \t\u00a0]+([0-9]+)(?:[ \t\u00a0][^\r\n]*)?\r?\n')
def section(text):
 if type(text)is not str:raise ValueError('text')
 headers=[(m.group(1),m.start(),m.end())for m in PATTERN.finditer(text)]
 found=[(i,h)for i,h in enumerate(headers)if h[0]=='5'];span=None
 if len(found)==1:
  i,h=found[0];span=dict(start=h[2],end=headers[i+1][1]if i+1<len(headers)else len(text))
 return dict(main5_count=len(found),body_span=span)
