import hashlib
def tokens(content):
 result=[];word=bytearray()
 for byte in content:
  if byte in (32,9):
   if word:result.append(bytes(word));word.clear()
  else:word.append(byte)
 if word:result.append(bytes(word))
 return result
def header(fields):
 if len(fields)!=3 or fields[0]!=b'WORD'or not 1<=len(fields[1])<=16:raise ValueError('header arity/opaque field')
 pieces=fields[2].split(b'_')
 if len(pieces)!=3 or pieces[0]not in (b'trn',b'tst')or pieces[1]not in (b'UJI',b'UPV'):raise ValueError('session prefix')
 label=pieces[2]
 if len(label)!=6 or label[0]!=87 or label[3]!=45 or any(c<48 or c>57 for c in label[1:3])or label[4:]not in (b'01',b'02'):raise ValueError('session writer/repetition')
 number=10*(label[1]-48)+label[2]-48
 if number<1 or number>60:raise ValueError('writer number')
 return ('trn'if pieces[0]==b'trn'else'tst'),('UJI'if pieces[1]==b'UJI'else'UPV'),number,label[5]-48
def route(raw,limits):
 if type(raw)!=bytes or len(raw)>limits['source_cap']:raise ValueError('whole source frame')
 ledger=[];selected=bytearray();cursor=0;active=None;by_writer={};train=test=0
 while cursor<len(raw):
  if len(ledger)>=limits['line_cap']:raise ValueError('whole line count bound')
  stop=raw.find(b'\n',cursor);stop=len(raw)if stop<0 else stop+1;line=raw[cursor:stop]
  if len(line)>limits['line_byte_cap']:raise ValueError('whole raw line bound')
  content=line
  if content[-1:]==b'\n':
   content=content[:-1]
   if content[-1:]==b'\r':content=content[:-1]
  left=0;right=len(content)
  while left<right and content[left]in (32,9):left+=1
  while right>left and content[right-1]in (32,9):right-=1
  content=content[left:right];role=site=writer=rep=None;out_start=out_end=None
  if not content:kind='OPAQUE_BLANK'
  elif content[:2]==b'//':kind='OPAQUE_COMMENT'
  else:
   first_end=0
   while first_end<len(content)and content[first_end]not in (32,9):first_end+=1
   if content[:first_end]==b'WORD':
    role,site,writer,rep=header(tokens(content));active=role;kind='TRAIN_HEADER'if role=='trn'else'TST_HEADER_ROUTING_METADATA_ONLY'
    if role=='trn':train+=1
    else:test+=1
    if writer not in by_writer:by_writer[writer]=[[],[],0]
    state=by_writer[writer]
    if site not in state[0]:state[0].append(site)
    if role not in state[1]:state[1].append(role)
    state[2]+=1
   else:
    if active is None:raise ValueError('body before first role header')
    role=active;kind='TRAIN_BODY_OPAQUE'if role=='trn'else'TST_BODY_OPAQUE'
   if role=='trn':out_start=len(selected);selected.extend(line);out_end=len(selected)
  ledger.append(dict(line_index=len(ledger),start=cursor,end=stop,raw_bytes=stop-cursor,raw_SHA256=hashlib.sha256(line).hexdigest(),kind=kind,role=role,writer_number=writer,site=site,repetition=rep,TRAIN_output_start=out_start,TRAIN_output_end=out_end));cursor=stop
 rows=[]
 for n in sorted(by_writer):
  sites,roles,count=by_writer[n];rows.append(dict(writer_number=n,sites=sorted(sites),roles=sorted(roles),records=count))
 return dict(headers=train+test,trn_records=train,tst_records=test,writers=rows),ledger,bytes(selected)
