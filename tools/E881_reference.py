import io,tokenize,token,re,hashlib
def literal(t):
 if t.type!=token.STRING:return None
 m=re.fullmatch(r'''(["'])([A-Za-z0-9 ./_-]*)\1''',t.string);return m.group(2) if m else None
def analyze(raw,spec):
 if len(raw)>spec['source_cap']:raise ValueError('source byte bound')
 source=raw.decode('utf-8',errors='strict')
 for c in source:
  if 55296<=ord(c)<=57343 or ord(c)<32 and c not in ('\t','\n','\r','\f'):raise ValueError('unsupported source character')
 if '\r'in source.replace('\r\n',''):raise ValueError('standalone CR unsupported')
 tokens=list(tokenize.generate_tokens(io.StringIO(source).readline))
 if len(tokens)>spec['token_cap']:raise ValueError('token cap')
 candidates={name:[] for name in spec['selected_functions']}
 for i,t in enumerate(tokens):
  if t.type!=token.NAME or t.string!='def' or i+1>=len(tokens):continue
  name=tokens[i+1].string
  if name not in candidates:continue
  if t.start[0]>spec['observed_line_anchors'][name]:continue
  asynchronous=bool(i and tokens[i-1].type==token.NAME and tokens[i-1].string=='async')
  j=i+2;depth=0
  while j<len(tokens):
   s=tokens[j].string
   if tokens[j].type==token.OP:
    if s in '([{':depth+=1
    elif s in ')]}':depth-=1
    elif s==':' and depth==0:break
   j+=1
  j+=1
  while j<len(tokens) and tokens[j].type in [token.COMMENT,token.NL]:j+=1
  if j>=len(tokens) or tokens[j].type!=token.NEWLINE:
   stop=j
   while stop<len(tokens) and tokens[stop].type!=token.NEWLINE:stop+=1
   last=tokens[stop-1].end[0] if stop>j else t.start[0]
   if t.start[0]<=spec['observed_line_anchors'][name]<=last:raise ValueError('single-line selected suite unsupported')
   continue
  j+=1
  while j<len(tokens) and tokens[j].type in [token.COMMENT,token.NL]:j+=1
  if j>=len(tokens) or tokens[j].type!=token.INDENT:raise ValueError('selected suite indentation missing')
  suite=1;last_line=None;k=j+1
  while k<len(tokens):
   x=tokens[k]
   if x.type==token.INDENT:suite+=1
   elif x.type==token.DEDENT:
    suite-=1
    if suite==0:break
   elif x.type not in [token.COMMENT,token.NL,token.NEWLINE,token.ENDMARKER,token.ENCODING]:last_line=x.end[0]
   k+=1
  if last_line is None or suite!=0:raise ValueError('selected suite incomplete')
  if t.start[0]<=spec['observed_line_anchors'][name]<=last_line:
   if asynchronous:raise ValueError('async selected definition unsupported')
   candidates[name].append((t.start[0],last_line,i,k))
 chunks=raw.split(b'\n');rawlines=[v+b'\n' for v in chunks[:-1]]+[chunks[-1]];units=[];selected={}
 for name in spec['selected_functions']:
  if len(candidates[name])!=1:raise ValueError('selected name anchor missing or ambiguous')
  first,last,begin,end=candidates[name][0];body=b''.join(rawlines[first-1:last]);units.append(dict(name=name,start_line=first,end_line=last,source_excerpt=body.decode('utf-8'),excerpt_bytes=len(body),excerpt_SHA256=hashlib.sha256(body).hexdigest()));selected[name]=[t for t in tokens[begin:end] if t.type not in [token.INDENT,token.DEDENT,token.NEWLINE,token.NL,token.COMMENT,token.ENCODING,token.ENDMARKER]]
 seq=selected['_syscmd_ver'];literal_sequence=False;shell=False
 for i,t in enumerate(seq):
  previous=seq[i-1] if i else None;expression_start=previous is None or (previous.type not in [token.NAME,token.STRING,token.NUMBER] and previous.string not in [')',']']) or previous.type==token.NAME and previous.string in ['return','yield','in','if','else','not','and','or','assert','case']
  if t.type==token.OP and t.string in ['(','['] and expression_start:
   end=')' if t.string=='(' else ']'
   if i+6<len(seq) and [seq[i+2].string,seq[i+4].string]==[',',','] and [literal(seq[i+1]),literal(seq[i+3]),literal(seq[i+5])]==spec['expected_command_literals']:
    after=i+6
    if seq[after].string==',':after+=1
    if after<len(seq) and seq[after].string==end:literal_sequence=True
  if i+3<len(seq) and [x.string for x in seq[i:i+4]]==['subprocess','.','check_output','('] and (i==0 or seq[i-1].string!='.'):
   depth=1;j=i+4;lambda_header=False;lambda_seen=False
   while j<len(seq) and depth:
    value=seq[j].string
    if seq[j].type==token.OP and value in '([{':depth+=1
    elif seq[j].type==token.OP and value in ')]}':depth-=1
    elif seq[j].type==token.NAME and value=='lambda':
     lambda_seen=True
     if depth==1:lambda_header=True
    elif depth==1 and value==':':lambda_header=False
    elif depth==1 and not lambda_header and j+2<len(seq) and seq[j].type==token.NAME and value=='shell' and seq[j-1].string in ['(',','] and seq[j+1].string=='=':
     cursor=j+2;wrapped=0
     while cursor<len(seq) and seq[cursor].string=='(':wrapped+=1;cursor+=1
     is_true=cursor<len(seq) and seq[cursor].type==token.NAME and seq[cursor].string=='True';cursor+=1
     for _ in range(wrapped):
      if cursor>=len(seq) or seq[cursor].string!=')':is_true=False;break
      cursor+=1
     if is_true and cursor<len(seq) and seq[cursor].string in [',',')']:shell=True
    j+=1
   if lambda_seen:raise ValueError('unsupported lambda argument in selected subprocess call')
 def has_direct(name,callee):
  stream=selected[name]
  return any(t.type==token.NAME and t.string==callee and stream[i+1].string=='(' and (i==0 or stream[i-1].string not in ['.','def']) for i,t in enumerate(stream[:-1]))
 flags=dict(exact_three_command_literal=literal_sequence,check_output_shell_literal_true=shell,private_version_direct_syscmd_call=has_direct('_win32_ver','_syscmd_ver'),public_version_direct_private_call=has_direct('win32_ver','_win32_ver'))
 return dict(ready=True,source_bytes=len(raw),source_SHA256=hashlib.sha256(raw).hexdigest(),units=units,predicates=flags,prediction_all_static_occurrences=all(flags.values()),scope='ONLY_SELECTED_STATIC_OCCURRENCES_AND_EXACT_FUNCTION_LINES_NOT_BINDING_EFFECT_OR_CONTROL_FLOW_PROOF')
