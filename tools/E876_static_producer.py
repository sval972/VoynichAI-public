import ast,re,hashlib
def analyze(raw,cap=262144):
 if len(raw)>cap:raise ValueError('source bound')
 text=raw.decode('utf8',errors='strict')
 if any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('non scalar')
 tree=ast.parse(text);lines=text.splitlines();bindings=[]
 for node in tree.body:
  targets=node.targets if isinstance(node,(ast.Assign,ast.Delete)) else [node.target] if isinstance(node,(ast.AnnAssign,ast.AugAssign)) else []
  for target in targets:
   if not isinstance(target,ast.Name) or target.id!='__version__':continue
   line=lines[target.lineno-1];column=len(line.encode('utf8')[:target.col_offset].decode('utf8'));supported=False;literal=None;segment=ast.get_source_segment(text,node) or ''
   simple=isinstance(node,ast.Assign) and len(node.targets)==1 or isinstance(node,ast.AnnAssign) and isinstance(node.annotation,ast.Name) and node.annotation.id=='str'
   tail='' if node.end_lineno!=node.lineno else lines[node.end_lineno-1].encode('utf8')[node.end_col_offset:].decode('utf8').strip();match=re.fullmatch(r'''__version__(?:\s*:\s*str)?\s*=\s*(["'])([A-Za-z0-9._+!-]{1,128})\1\s*''',segment)
   if simple and column==0 and node.end_lineno==node.lineno and (not tail or tail.startswith('#')) and match:supported=True;literal=match.group(2)
   bindings.append(dict(line=target.lineno,column=column,literal=literal,supported=supported))
 if len(bindings)>8:raise ValueError('binding count cap')
 ready=len(bindings)==1 and bindings[0]['supported'];return dict(source_bytes=len(raw),source_SHA256=hashlib.sha256(raw).hexdigest(),bindings=bindings,binding_count=len(bindings),ready=ready,sole_literal=bindings[0]['literal'] if ready else None,scope='DIRECT_MODULE_TOP_LEVEL_ASSIGNMENTS_ONLY_NOT_RUNTIME_OR_EFFECT_PROOF')
