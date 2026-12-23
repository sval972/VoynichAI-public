import ast,copy,json,hashlib
ADDITIONS={'tokenizer_BOS':49406,'tokenizer_EOS':49407}
def canonical(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')).hexdigest()
def complete(original,additions):
 if type(additions)is not dict or additions!=ADDITIONS or any(type(v)is not int for v in additions.values())or any(k in original for k in additions):raise ValueError('ONLY_DECLARED_ABSENT_INTEGER_KEYS')
 out=copy.deepcopy(original)
 for k,v in additions.items():out[k]=v
 verify(original,out,additions);return out
def reference(original,additions):
 if sorted(additions)!=['tokenizer_BOS','tokenizer_EOS']or type(additions['tokenizer_BOS'])is not int or type(additions['tokenizer_EOS'])is not int or (additions['tokenizer_BOS'],additions['tokenizer_EOS'])!=(49406,49407):raise ValueError('EXACT_FROZEN_TOKEN_CONSTANTS')
 if set(original)&set(additions):raise ValueError('NO_EXISTING_KEY_REPLACEMENT')
 result=json.loads(json.dumps(original,ensure_ascii=True,allow_nan=False));result['tokenizer_BOS']=49406;result['tokenizer_EOS']=49407
 verify(original,result,additions);return result
def verify(original,completed,additions=ADDITIONS):
 if set(completed)!=set(original)|set(additions)or any(type(completed.get(k))is not int or completed[k]!=v for k,v in additions.items()):raise ValueError('EXACT_COMPLETED_SCHEMA_KEYS')
 reduced={k:v for k,v in completed.items()if k not in additions}
 if canonical(reduced)!=canonical(original):raise ValueError('ORIGINAL_CONFIGURATION_SEMANTICS_CHANGED')
 return True
def reachable_keys(source,function_names):
 tree=ast.parse(source);keys=set()
 def visit(node):
  if isinstance(node,ast.IfExp)and isinstance(node.test,ast.Name)and node.test.id=='synthetic':visit(node.orelse);return
  if isinstance(node,ast.If)and isinstance(node.test,ast.Name)and node.test.id=='synthetic':
   for item in node.orelse:visit(item)
   return
  if isinstance(node,ast.Subscript)and isinstance(node.value,ast.Name)and node.value.id=='reg'and isinstance(node.slice,ast.Constant)and type(node.slice.value)is str:keys.add(node.slice.value)
  for child in ast.iter_child_nodes(node):visit(child)
 for fn in tree.body:
  if isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef))and fn.name in function_names:
   for body in fn.body:visit(body)
 return keys
def validate_required(configuration,keys):
 missing=sorted(set(keys)-set(configuration))
 if missing:raise ValueError('PRODUCTION_SCHEMA_MISSING_KEYS')
 if configuration.get('tokenizer_BOS')!=49406 or configuration.get('tokenizer_EOS')!=49407 or type(configuration.get('tokenizer_BOS'))is not int or type(configuration.get('tokenizer_EOS'))is not int:raise ValueError('EXACT_TOKEN_CONSTANT_TYPES')
 return True
