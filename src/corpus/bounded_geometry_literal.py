"""Decode a declared JSON/Python-literal subset, without executing code."""
import ast,json,math,hashlib

def _pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('DUPLICATE_KEY')
        result[key]=value
    return result

def decode_geometry_literal(raw,maximum_codepoints=50000,maximum_nodes=10000,maximum_depth=64):
    if type(raw) is not str or len(raw)>maximum_codepoints:raise ValueError('LITERAL_INPUT_BOUND')
    kind='STRICT_JSON'
    try:
        obj=json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda value:(_ for _ in ()).throw(ValueError('NONFINITE_CONSTANT')))
    except json.JSONDecodeError:
        kind='BOUNDED_PYTHON_LITERAL';tree=ast.parse(raw,mode='eval');stack=[(tree,0)];count=0
        while stack:
            node,depth=stack.pop();count+=1
            if count>maximum_nodes or depth>maximum_depth:raise ValueError('AST_BOUND')
            if not isinstance(node,(ast.Expression,ast.Dict,ast.List,ast.Constant,ast.UnaryOp,ast.USub,ast.UAdd,ast.Load)):raise ValueError('UNSUPPORTED_AST_NODE')
            if isinstance(node,ast.Constant):
                if type(node.value) not in [str,int,float,bool,type(None)] or type(node.value) is float and not math.isfinite(node.value):raise ValueError('UNSUPPORTED_CONSTANT')
            if isinstance(node,ast.Dict):
                if any(not isinstance(k,ast.Constant) or type(k.value) is not str for k in node.keys):raise ValueError('STRING_KEYS_REQUIRED')
                keys=[k.value for k in node.keys]
                if len(keys)!=len(set(keys)):raise ValueError('DUPLICATE_KEY')
            stack.extend((child,depth+1) for child in ast.iter_child_nodes(node))
        obj=ast.literal_eval(tree)
    # Apply type/depth/size/finite constraints to both serialization paths.
    stack=[(obj,0)];count=0
    while stack:
        value,depth=stack.pop();count+=1
        if count>maximum_nodes or depth>maximum_depth:raise ValueError('VALUE_BOUND')
        if type(value) is dict:
            if any(type(k) is not str for k in value):raise ValueError('STRING_KEYS_REQUIRED')
            stack.extend((v,depth+1) for v in value.values())
        elif type(value) is list:stack.extend((v,depth+1) for v in value)
        elif type(value) not in [str,int,float,bool,type(None)] or type(value) is float and not math.isfinite(value):raise ValueError('UNSUPPORTED_VALUE')
    canonical=json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    return dict(kind=kind,canonical_JSON=canonical,canonical_UTF8_sha256=hashlib.sha256(canonical.encode('utf8')).hexdigest(),no_code_execution=True,raw_source_unchanged=True)
