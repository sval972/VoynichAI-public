import ast,hashlib,re
def analyze(raw,spec):
 if len(raw)>spec['source_cap']:raise ValueError('source byte cap')
 text=raw.decode('utf8',errors='strict')
 if any(0xD800<=ord(c)<=0xDFFF or ord(c)<32 and c not in '\r\n\t\f' for c in text) or '\r'in text.replace('\r\n',''):raise ValueError('unsupported source scalar/newline layout')
 tree=ast.parse(text);allnodes=list(ast.walk(tree))
 if len(allnodes)>spec['AST_node_cap']:raise ValueError('AST node cap')
 pieces=raw.split(b'\n');lines=[v+b'\n' for v in pieces[:-1]]+[pieces[-1]];units=[];nodes={}
 for name in spec['selected_functions']:
  anchor=spec['observed_line_anchors'][name];found=[n for n in allnodes if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name and n.lineno<=anchor<=n.end_lineno]
  if len(found)!=1 or type(found[0])is not ast.FunctionDef or found[0].lineno==found[0].end_lineno:raise ValueError('missing ambiguous async or single-line selected definition')
  n=found[0];body=b''.join(lines[n.lineno-1:n.end_lineno]);units.append(dict(name=name,start_line=n.lineno,end_line=n.end_lineno,source_excerpt=body.decode('utf8'),excerpt_bytes=len(body),excerpt_SHA256=hashlib.sha256(body).hexdigest()));nodes[name]=n
 commands=spec['expected_command_literals'];command_literal=False;shell=False
 for n in ast.walk(nodes['_syscmd_ver']):
  if type(n)in [ast.Tuple,ast.List] and len(n.elts)==3 and all(type(e)is ast.Constant and type(e.value)is str for e in n.elts) and [e.value for e in n.elts]==commands:
   outer=ast.get_source_segment(text,n).strip();spellings=[ast.get_source_segment(text,e) for e in n.elts];simple=all(re.fullmatch(r'''(["'])([A-Za-z0-9 ./_-]*)\1''',s) for s in spellings)
   if outer and outer[0]in '([' and outer[-1]==(')' if outer[0]=='(' else ']') and simple:command_literal=True
  if type(n)is ast.Call and type(n.func)is ast.Attribute and type(n.func.value)is ast.Name and n.func.value.id=='subprocess' and n.func.attr=='check_output':
   if any(type(x)is ast.Lambda for x in ast.walk(n)):raise ValueError('unsupported lambda argument context in selected check_output call')
   if any(k.arg=='shell' and type(k.value)is ast.Constant and k.value.value is True for k in n.keywords):shell=True
 def direct(node,callee):return any(type(n)is ast.Call and type(n.func)is ast.Name and n.func.id==callee for n in ast.walk(node))
 predicates=dict(exact_three_command_literal=command_literal,check_output_shell_literal_true=shell,private_version_direct_syscmd_call=direct(nodes['_win32_ver'],'_syscmd_ver'),public_version_direct_private_call=direct(nodes['win32_ver'],'_win32_ver'))
 return dict(ready=True,source_bytes=len(raw),source_SHA256=hashlib.sha256(raw).hexdigest(),units=units,predicates=predicates,prediction_all_static_occurrences=all(predicates.values()),scope='ONLY_SELECTED_STATIC_OCCURRENCES_AND_EXACT_FUNCTION_LINES_NOT_BINDING_EFFECT_OR_CONTROL_FLOW_PROOF')
