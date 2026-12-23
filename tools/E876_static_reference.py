import io,tokenize,token,keyword,hashlib
def literal(raw):
 if len(raw)<3 or raw[0]not in "'\"" or raw[-1]!=raw[0]:return None
 content=raw[1:-1]
 if not 1<=len(content)<=128 or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._+!-' for c in content):return None
 return content
def analyze(raw,cap=262144):
 if len(raw)>cap:raise ValueError('raw source length')
 text=raw.decode('utf-8',errors='strict')
 if any(ord(c)in range(0xD800,0xE000) for c in text):raise ValueError('scalar source')
 bindings=[];statement=[];indent=0
 def finish(items):
  if not items:return
  if items[0].type==token.NAME and keyword.iskeyword(items[0].string) and items[0].string!='del':return
  depth=0
  for j,t in enumerate(items):
   if t.string in ['(', '[', '{']:depth+=1
   if t.string in [')', ']', '}']:depth-=1
   if depth or t.type!=token.NAME or t.string!='__version__' or j and items[j-1].string=='.':continue
   following=items[j+1].string if j+1<len(items) else None;deleting=items[0].string=='del'
   if not deleting and following not in ['=',':','+=','-=','*=','/=','//=','%=','**=','|=','&=','^=','>>=','<<=']:continue
   value=None
   if j==0:
    if len(items)==3 and items[1].string=='=' and items[2].type==token.STRING:value=literal(items[2].string)
    elif len(items)==5 and [s.string for s in items[:4]]==['__version__',':','str','='] and items[4].type==token.STRING:value=literal(items[4].string)
   bindings.append(dict(line=t.start[0],column=t.start[1],literal=value,supported=value is not None))
 for t in tokenize.generate_tokens(io.StringIO(text).readline):
  if t.type==token.INDENT:indent+=1;continue
  if t.type==token.DEDENT:indent-=1;continue
  if indent:continue
  if t.type==token.NEWLINE:finish(statement);statement=[]
  elif t.type not in [token.NL,token.COMMENT,token.ENDMARKER,token.ENCODING]:statement.append(t)
 finish(statement)
 if len(bindings)>8:raise ValueError('too many direct bindings')
 ready=len(bindings)==1 and bindings[0]['supported'];return dict(source_bytes=len(raw),source_SHA256=hashlib.sha256(raw).hexdigest(),bindings=bindings,binding_count=len(bindings),ready=ready,sole_literal=bindings[0]['literal'] if ready else None,scope='DIRECT_MODULE_TOP_LEVEL_ASSIGNMENTS_ONLY_NOT_RUNTIME_OR_EFFECT_PROOF')
