"""Frozen E115 Arabic electronic chunks. No historical-reading certification."""
import re,unicodedata

def edge(c):return unicodedata.category(c).startswith('P') or c in '<>'

def chunks(text,letters,marks):
 allowed=set(letters);drop=set(marks);out=[]
 for i,m in enumerate(re.finditer(r'\S+',text)):
  raw=m.group();a=0;z=len(raw)
  while a<z and edge(raw[a]):a+=1
  while z>a and edge(raw[z-1]):z-=1
  core=raw[a:z];nfc=unicodedata.normalize('NFC',core);removed=[dict(nfc_index=j,character=c) for j,c in enumerate(nfc) if c in drop];normalized=''.join(c for c in nfc if c not in drop);bad=sorted(set(normalized)-allowed);reasons=[]
  if not normalized:reasons.append('empty_core')
  if bad:reasons.append('unsupported_codepoints')
  out.append(dict(ordinal=i,paragraph_text_start=m.start(),paragraph_text_end=m.end(),surface=raw,prefix=raw[:a],suffix=raw[z:],raw_core=core,nfc_core=nfc,removed_vowels=removed,normalized_core=normalized,unsupported=bad,reasons=reasons,eligible=not reasons,literal_notation=any(c in '<>[]' for c in raw)))
 return out

def runs(rows):
 out=[];run=[]
 for r in rows:
  if r['eligible']:run.append(r)
  elif run:out.append(run);run=[]
 if run:out.append(run)
 return out
