"""Shared mechanical pins/prologue gate; no target selection or source text output."""
from pathlib import Path
import re,hashlib
R=Path(__file__).resolve().parents[1]
T='http://www.tei-c.org/ns/1.0';X='http://www.w3.org/XML/1998/namespace'
def material(s):
 from tools import E990_io as io
 fields={'version','xml','entities','schema','element_cap','depth_cap','target_scalar_cap','projection_scalar_cap','no_source_text_display_or_request'}
 if type(s)is not dict or set(s)!=fields or s['version']!='E990_CACHED_ONE_XML_REF_V1'or s['element_cap']!=1000000 or type(s['element_cap'])is not int or s['depth_cap']!=128 or type(s['depth_cap'])is not int or s['target_scalar_cap']!=2048 or type(s['target_scalar_cap'])is not int or s['projection_scalar_cap']!=4096 or type(s['projection_scalar_cap'])is not int or s['no_source_text_display_or_request']is not True:raise ValueError('fixed spec')
 data={};pins={};frames={}
 for key,cap in [('xml',8*2**20),('entities',2*2**20),('schema',2*2**20)]:
  v=s[key];keys={'path','bytes','sha256'}|({'approved_external_ID'}if key=='entities'else set())
  if type(v)is not dict or set(v)!=keys or type(v['path'])is not str or type(v['bytes'])is not int or not 0<=v['bytes']<=cap or type(v['sha256'])is not str or len(v['sha256'])!=64 or any(c not in '0123456789abcdef'for c in v['sha256']):raise ValueError('input descriptors')
  p=io.local(v['path'])
  if p.stat().st_size!=v['bytes']:raise ValueError('size before read')
  raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
  if h!=v['sha256']:raise ValueError('input hash')
  data[key]=raw;pins[v['path']]=h;frames[key]=dict(bytes=len(raw),SHA256=h)
 approved=s['entities']['approved_external_ID']
 if approved!='https://www.menota.org/menota-entities.txt':raise ValueError('offline whitelist')
 text=data['xml'].decode('utf8');ent=data['entities'].decode('utf8');start=text.find('<TEI ')
 if start<0:raise ValueError('expected lexical root')
 prefix=text[:start];clean_prefix=re.sub(r'<!--.*?-->','',prefix,flags=re.S);clean_ent=re.sub(r'<!--.*?-->','',ent,flags=re.S)
 decl=re.match(r'\ufeff?\s*<\?xml\s+(.*?)\?>',text,re.S)
 if decl:
  encoding=re.search(r'\bencoding\s*=\s*([\"\x27])(.*?)\1',decl[1])
  if encoding and encoding[2].upper()!='UTF-8':raise ValueError('only UTF8 declaration admitted')
 if re.search(r'\bPUBLIC\b',clean_prefix)or re.search(r'\b(?:SYSTEM|PUBLIC)\b',clean_ent):raise ValueError('public or nested external declarations')
 for m in re.finditer(r'\bSYSTEM\s+([\"\x27])(.*?)\1',clean_prefix,re.S):
  if m[2]!=approved:raise ValueError('unapproved external declaration')
 # Validate the actual prologue/DTD with a dummy root, never body/reference data.
 from src.corpus.structured_tei import parse
 parse((prefix+'<TEI/>').encode('utf8'),{approved:data['entities']})
 schema=io.decode(data['schema'])
 if type(schema)is not dict:raise ValueError('schema object required')
 for key in ['element_counts','attribute_counts']:
  v=schema.get(key)
  if type(v)is not dict or any(type(k)is not str or type(n)is not int or n<0 for k,n in v.items()):raise ValueError('schema count types')
 if sum(schema['element_counts'].values())>s['element_cap']:raise ValueError('schema element cap')
 return data,schema,frames,pins,start
def unchanged(pins):
 from tools import E990_io as io
 for p,h in pins.items():
  if io.sha(p)!=h:raise ValueError('input changed')
