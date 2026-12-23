import re,urllib.parse
from tools.E990_offline import material,unchanged,T,X
def address(value):
 if type(value)is not str or not 1<=len(value)<=2048 or not value.startswith(('http://','https://'))or any(ord(c)<33 or ord(c)>126 or c=='\\'for c in value):return False
 try:p=urllib.parse.urlsplit(value)
 except ValueError:return False
 if p.scheme not in ['http','https']or not p.netloc or '@'in p.netloc or '['in p.netloc or ']'in p.netloc:return False
 match=re.fullmatch(r'([^:]+)(?::([0-9]+))?',p.netloc)
 if not match:return False
 host,port=match.groups()
 if len(host)>253 or any(not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',label)for label in host.split('.')):return False
 if port is not None and(not 1<=len(port)<=20 or not 1<=int(port)<=65535):return False
 return True
def inspect_problem(s,diagnostic_path):
 from tools import E990_io as io
 from src.corpus.structured_tei import parse
 data,schema,frames,pins,start=material(s);root,meta=parse(data['xml'],{s['entities']['approved_external_ID']:data['entities']})
 if root.tag!=T+'|TEI'or root.start!=len(data['xml'].decode('utf8')[:start].encode('utf8')):raise ValueError('root contract')
 if meta['element_counts']!=schema['element_counts']or meta['attribute_counts']!=schema['attribute_counts']:raise ValueError('complete schema anchor')
 rows=[];ordinal=0;max_depth=0
 def visit(node,ancestors):
  nonlocal ordinal,max_depth
  here=ordinal;ordinal+=1;max_depth=max(max_depth,len(ancestors)+1)
  if ordinal>s['element_cap']or max_depth>s['depth_cap']:raise ValueError('tree bounds')
  if node.tag==T+'|ref':
   value=node.attrs.get('target');rows.append(dict(element_ordinal=here,path=node.path,ancestor_tags=ancestors,target_present='target'in node.attrs,target=value,under_sourceDesc=T+'|sourceDesc'in ancestors,basic_HTTP_candidate=address(value)))
  from src.corpus.structured_tei import Node
  for child in node.children:
   if isinstance(child,Node):visit(child,ancestors+[node.tag])
 visit(root,[]);targets=sum(r['target_present']for r in rows);prediction=len(rows)==1 and targets==1 and rows[0]['under_sourceDesc']and rows[0]['basic_HTTP_candidate']
 result=dict(inputs=frames,element_count=ordinal,max_depth=max_depth,TEI_ref_count=len(rows),TEI_ref_target_count=targets,refs=rows,prediction_pass=prediction,P1='SOURCE_DESCRIPTION_ADDRESS_CANDIDATE_ONLY'if prediction else'NO_SINGLE_SOURCE_DESCRIPTION_ADDRESS_CANDIDATE',source_or_image_role_authentication=False)
 io.write(diagnostic_path,dict(algorithm='E012_OFFLINE_EXPAT_TREE_AND_URLSPLIT',complete_element_attribute_counts_agree=True,unapproved_external_reads=0,ref_text_or_body_text_extracted=False,transient_source_text_tree_buffered_by_existing_parser=True,shared_prologue_validator_only=True));unchanged(pins);return result
