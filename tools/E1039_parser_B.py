import hashlib
class Refusal(ValueError):
 def __init__(self,reason,offset=0):self.reason=reason;self.offset=offset;super().__init__(reason+'@'+str(offset))
def integer(token):
 if type(token)!=bytes or not token:raise ValueError('signed_integer_lexeme')
 sign=1;cursor=0
 if token[0]in (43,45):sign=-1 if token[0]==45 else 1;cursor=1
 if not 1<=len(token)-cursor<=10:raise ValueError('signed_integer_lexeme')
 value=0
 for c in token[cursor:]:
  if c<48 or c>57:raise ValueError('signed_integer_lexeme')
  value=10*value+c-48
 value*=sign
 if value< -2147483648 or value>2147483647:raise ValueError('signed_integer_range')
 return value
def unsigned(token,maximum):
 if type(token)!=bytes or not 1<=len(token)<=10:raise ValueError('unsigned_count_lexeme')
 value=0
 for c in token:
  if c not in range(48,58):raise ValueError('unsigned_count_lexeme')
  value=value*10+c-48
 if value==0 or value>maximum:raise ValueError('unsigned_count_range')
 return value
def parse(raw,p):
 if type(raw)!=bytes or len(raw)>p['source_cap']:raise Refusal('source_bytes')
 spans=[];position=0
 while position<len(raw):
  if len(spans)>=p['line_cap']:raise Refusal('line_count')
  end=raw.find(b'\n',position);end=len(raw)if end<0 else end+1
  if end-position>p['line_byte_cap']:raise Refusal('line_bytes',position)
  spans.append((position,end));position=end
 declaration={r['writer_number']:r['site']for r in p['TRAIN_writer_declaration']};index=number=0
 def line(i):
  first,last=spans[i];content_end=last;ending='NONE'
  if raw[last-1:last]==b'\n':
   content_end-=1;ending='LF'
   if content_end>first and raw[content_end-1:content_end]==b'\r':content_end-=1;ending='CRLF'
  fields=[];j=first
  while j<content_end:
   while j<content_end and raw[j]in (32,9):j+=1
   if j==content_end:break
   start=j
   while j<content_end and raw[j]not in (32,9):j+=1
   fields.append((raw[start:j],start,j))
  return dict(line_index=i,start=first,end=last,ending=ending,raw_SHA256=hashlib.sha256(raw[first:last]).hexdigest()),fields
 while index<len(spans):
  start=spans[index][0]
  if number>=p['record_cap']:raise Refusal('record_count',start)
  try:
   frame,fields=line(index);frames=[frame]
   if len(fields)!=3 or fields[0][0]!=b'WORD':raise ValueError('WORD_header')
   label=fields[1][0].decode('utf8','strict')
   if len(label)!=1 or ord(label)in range(55296,57344):raise ValueError('single_scalar_label')
   parts=fields[2][0].split(b'_')
   if len(parts)!=3 or parts[0]!=b'trn'or parts[1]not in (b'UJI',b'UPV'):raise ValueError('TRAIN_session')
   session=parts[2]
   if len(session)!=6 or session[0]!=87 or session[3]!=45 or session[4:]not in (b'01',b'02')or any(c<48 or c>57 for c in session[1:3]):raise ValueError('TRAIN_session')
   writer=10*(session[1]-48)+session[2]-48;repetition=session[5]-48;site='UJI'if parts[1]==b'UJI'else'UPV'
   if writer not in declaration or declaration[writer]!=site:raise ValueError('TRAIN_writer_declaration')
   header=dict(character=label,codepoint=ord(label),UTF8_hex=fields[1][0].hex(),role='trn',site=site,writer_number=writer,repetition=repetition,WORD_span=list(fields[0][1:]),character_span=list(fields[1][1:]),session_span=list(fields[2][1:]));index+=1
   if index==len(spans):raise ValueError('missing_NUMSTROKES')
   frame,fields=line(index);frames.append(frame)
   if len(fields)!=2 or fields[0][0]!=b'NUMSTROKES':raise ValueError('NUMSTROKES_arity')
   groups=unsigned(fields[1][0],5);group_lexeme=fields[1][0].decode('ascii');group_span=list(fields[1][1:]);marker_span=list(fields[0][1:]);index+=1;strokes=[]
   for group in range(groups):
    if index==len(spans):raise ValueError('missing_POINTS')
    frame,fields=line(index);frames.append(frame)
    if len(fields)<3 or fields[0][0]!=b'POINTS'or fields[2][0]!=b'#':raise ValueError('POINTS_prefix')
    count=unsigned(fields[1][0],100000)
    if len(fields)-3!=count*2:raise ValueError('POINTS_arity')
    points=[];j=3
    while j<len(fields):
     x=fields[j];y=fields[j+1];points.append([integer(x[0]),integer(y[0]),x[0].decode('ascii'),y[0].decode('ascii'),x[1],x[2],y[1],y[2]]);j+=2
    strokes.append(dict(point_count=count,count_lexeme=fields[1][0].decode('ascii'),count_span=list(fields[1][1:]),POINTS_span=list(fields[0][1:]),hash_span=list(fields[2][1:]),points=points));index+=1
   record=dict(ordinal=number,start=start,end=frames[-1]['end'],header=header,lines=frames,stroke_count=groups,stroke_count_lexeme=group_lexeme,stroke_count_span=group_span,NUMSTROKES_span=marker_span,strokes=strokes)
  except (ValueError,UnicodeError)as e:raise Refusal(str(e),start)
  yield record;number+=1
