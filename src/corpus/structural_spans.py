"""Lossless UTF-8 line and mARkdown paragraph span inventory; no normalization."""
import hashlib

def inventory(raw):
 text=raw.decode('utf-8');rows=[];co=bo=0
 for n,line in enumerate(text.splitlines(keepends=True),1):
  b=line.encode('utf-8');kind='metadata' if line.startswith('#META#') else 'paragraph' if line.startswith('# ') else 'continuation' if line.startswith('~~') else 'blank' if not line.strip() else 'other'
  rows.append(dict(line=n,char_start=co,char_end=co+len(line),byte_start=bo,byte_end=bo+len(b),kind=kind));co+=len(line);bo+=len(b)
 starts=[r for r in rows if r['kind']=='paragraph'];blocks=[]
 for i,r in enumerate(starts):
  end=starts[i+1] if i+1<len(starts) else dict(char_start=len(text),byte_start=len(raw));a=r['byte_start'];z=end['byte_start']
  blocks.append(dict(ordinal=i+1,char_start=r['char_start'],char_end=end['char_start'],byte_start=a,byte_end=z,sha256=hashlib.sha256(raw[a:z]).hexdigest()))
 return rows,blocks
