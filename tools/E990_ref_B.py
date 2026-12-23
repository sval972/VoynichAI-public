import re,xml.etree.ElementTree as ET
from collections import Counter
from tools.E990_offline import material,unchanged,T,X
def address(v):
 if type(v)!=str or len(v)<1 or len(v)>2048:return False
 if v[:7]=='http://':tail=v[7:]
 elif v[:8]=='https://':tail=v[8:]
 else:return False
 if any(ord(c)<33 or ord(c)>126 or c=='\\'for c in v):return False
 end=len(tail)
 for c in '/?#':
  i=tail.find(c)
  if i>=0:end=min(end,i)
 authority=tail[:end]
 if not authority or any(c in authority for c in '@[]')or authority.count(':')>1:return False
 if ':'in authority:
  host,port=authority.split(':')
  if not 1<=len(port)<=20 or any(c not in '0123456789'for c in port):return False
  number=0
  for c in port:number=number*10+ord(c)-48
  if not 1<=number<=65535:return False
 else:host=authority
 if len(host)>253:return False
 alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
 for label in host.split('.'):
  if not 1<=len(label)<=63 or label[0]not in alpha or label[-1]not in alpha or any(c not in alpha+'-'for c in label):return False
 return True
def qualified(tag):return tag[1:].replace('}','|',1)if tag.startswith('{')else tag
def inspect_problem(s,diagnostic_path):
 from tools import E990_io as io
 raw,schema,frames,pins,start=material(s);text=raw['xml'].decode('utf8');prefix=text[:start];entities=raw['entities'].decode('utf8');definitions={}
 pat=r'<!ENTITY\s+([A-Za-z_][A-Za-z0-9_.:-]*)\s+([\"\x27])(.*?)\2\s*>'
 for source in [entities,prefix]:
  for match in re.finditer(pat,re.sub(r'<!--.*?-->','',source,flags=re.S),re.S):definitions.setdefault(match[1],match[3])
 for value in definitions.values():
  if re.search(r'&(?!(?:#x[0-9A-Fa-f]+|#[0-9]+);)',value):raise ValueError('unsupported nested named definition')
 def expand(m):
  name=m[1]
  if name is None:return m[0]
  if name not in definitions:
   if name in ['amp','lt','gt','quot','apos']:return m[0]
   raise ValueError('unresolved entity')
  value=re.sub(r'&#(x[0-9A-Fa-f]+|[0-9]+);',lambda n:chr(int(n[1][1:],16)if n[1].startswith('x')else int(n[1])),definitions[name])
  return ''.join('&#x'+format(ord(c),'X')+';'for c in value)
 cleaned=re.sub(r'<!--.*?-->|<!\[CDATA\[.*?\]\]>|<\?.*?\?>|&([A-Za-z_][A-Za-z0-9_.:-]*);',expand,text[start:],flags=re.S)
 root=ET.fromstring(cleaned)
 if root.tag!='{'+T+'}TEI':raise ValueError('root namespace')
 counts=Counter(qualified(e.tag)for e in root.iter());attrs=Counter(qualified(e.tag)+' @'+qualified(k)for e in root.iter()for k in e.attrib)
 if dict(counts)!=schema['element_counts']or dict(attrs)!=schema['attribute_counts']:raise ValueError('schema reconstruction')
 refs=[];seen_ids=set();ordinal=0;deepest=0
 def visit(node,path,parents):
  nonlocal ordinal,deepest
  here=ordinal;ordinal+=1;deepest=max(deepest,len(parents)+1)
  if ordinal>s['element_cap']or deepest>s['depth_cap']:raise ValueError('depth/count')
  ident=node.attrib.get('{'+X+'}id')
  if ident:
   if ident in seen_ids:raise ValueError('duplicate XML id')
   seen_ids.add(ident)
  tag=qualified(node.tag)
  if tag==T+'|ref':
   val=node.attrib.get('target');refs.append({'element_ordinal':here,'path':path,'ancestor_tags':list(parents),'target_present':'target'in node.attrib,'target':val,'under_sourceDesc':T+'|sourceDesc'in parents,'basic_HTTP_candidate':address(val)})
  counter={}
  for child in node:
   label=qualified(child.tag);counter[label]=counter.get(label,0)+1;visit(child,path+'/'+label+'['+str(counter[label])+']',parents+[tag])
 visit(root,'/'+qualified(root.tag)+'[1]',[]);target_count=sum(1 for r in refs if r['target_present']);answer=len(refs)==1 and target_count==1 and refs[0]['under_sourceDesc']and refs[0]['basic_HTTP_candidate']
 result={'inputs':frames,'element_count':ordinal,'max_depth':deepest,'TEI_ref_count':len(refs),'TEI_ref_target_count':target_count,'refs':refs,'prediction_pass':answer,'P1':'SOURCE_DESCRIPTION_ADDRESS_CANDIDATE_ONLY'if answer else'NO_SINGLE_SOURCE_DESCRIPTION_ADDRESS_CANDIDATE','source_or_image_role_authentication':False}
 io.write(diagnostic_path,dict(algorithm='LOCAL_NUMERIC_ENTITY_EXPANSION_ELEMENTTREE_AND_MANUAL_AUTHORITY',complete_element_attribute_counts_agree=True,unapproved_external_reads=0,ref_text_or_body_text_extracted=False,complete_existing_UTF8_XML_machine_decoded_not_emitted=True,shared_prologue_validator_only=True));unchanged(pins);return result
