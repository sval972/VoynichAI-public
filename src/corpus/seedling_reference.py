"""E193 deterministic byte roles and declared reference-only Unicode token views."""
import hashlib,unicodedata

def byte_roles(payload):
 if not isinstance(payload,bytes):raise TypeError('Exact payload bytes required')
 ends=[i+1 for i,b in enumerate(payload) if b==10]
 if payload and (not ends or ends[-1]!=len(payload)):ends.append(len(payload))
 starts=[0]+ends[:-1];lines=list(zip(starts,ends));H=min(4,len(lines));N=len(lines)-H;T=66*N//100;C=17*N//100
 cuts=[0,H,H+T,H+T+C,len(lines)];out=[]
 for role,a,b in zip(('DOCUMENTARY_HEADER_REFERENCE','REFERENCE_TRAIN','CAL_CLOSED','FINAL_CLOSED'),cuts,cuts[1:]):
  left=lines[a][0] if a<len(lines) else len(payload);right=lines[b-1][1] if b>a else left
  out.append(dict(role=role,first_line=a,line_count=b-a,start_byte=left,end_byte=right,byte_count=right-left,sha256=hashlib.sha256(payload[left:right]).hexdigest()))
 return dict(total_LF_lines=len(lines),body_lines=N,roles=out)

def reference_views(text):
 if not isinstance(text,str):raise TypeError('Decoded reference string required')
 normalized=unicodedata.normalize('NFC',text).lower();words=[];current=[];orphan=0
 for c in normalized:
  k=unicodedata.category(c)[0]
  if k=='L' or (k=='M' and current):current.append(c)
  else:
   if k=='M':orphan+=1
   if current:words.append(''.join(current));current=[]
 if current:words.append(''.join(current))
 return dict(LITERAL_WS=text.split(),LETTER_RUN_NFC_LOWER=words),dict(NFC_changes=unicodedata.normalize('NFC',text)!=text,lowercase_changes=normalized!=unicodedata.normalize('NFC',text),orphan_mark_count=orphan,reference_codepoints=len(text),normalized_codepoints=len(normalized))
