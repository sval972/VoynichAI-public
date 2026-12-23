import re,hashlib
class Refusal(ValueError):
 def __init__(self,reason,offset=0):self.reason=reason;self.offset=offset;super().__init__(reason+'@'+str(offset))
def integer(token):
 if not re.fullmatch(rb'[+-]?[0-9]{1,10}',token):raise ValueError('signed_integer_lexeme')
 n=int(token)
 if not -2147483648<=n<=2147483647:raise ValueError('signed_integer_range')
 return n
def unsigned(token,maximum):
 if not re.fullmatch(rb'[0-9]{1,10}',token):raise ValueError('unsigned_count_lexeme')
 n=int(token)
 if not 1<=n<=maximum:raise ValueError('unsigned_count_range')
 return n
def parse(raw,p):
 if type(raw)is not bytes or len(raw)>p['source_cap']:raise Refusal('source_bytes')
 try:raw.decode('utf8','strict')
 except UnicodeError as e:raise Refusal('UTF8',e.start)
 pieces=raw.split(b'\n');lines=[x+b'\n'for x in pieces[:-1]]
 if pieces[-1]:lines.append(pieces[-1])
 if len(lines)>p['line_cap']:raise Refusal('line_count')
 offsets=[];offset=0
 for line in lines:
  if len(line)>p['line_byte_cap']:raise Refusal('line_bytes',offset)
  offsets.append(offset);offset+=len(line)
 sites={d['writer_number']:d['site']for d in p['TRAIN_writer_declaration']};cursor=ordinal=0
 def lex(index):
  line=lines[index];start=offsets[index];content=line[:-2]if line.endswith(b'\r\n')else line[:-1]if line.endswith(b'\n')else line;ending='CRLF'if line.endswith(b'\r\n')else'LF'if line.endswith(b'\n')else'NONE';tokens=[(m[0],start+m.start(),start+m.end())for m in re.finditer(rb'[^ \t]+',content)];frame=dict(line_index=index,start=start,end=start+len(line),ending=ending,raw_SHA256=hashlib.sha256(line).hexdigest());return frame,tokens
 while cursor<len(lines):
  start=offsets[cursor]
  if ordinal>=p['record_cap']:raise Refusal('record_count',start)
  try:
   frame,tokens=lex(cursor);frames=[frame]
   if len(tokens)!=3 or tokens[0][0]!=b'WORD':raise ValueError('WORD_header')
   character=tokens[1][0].decode('utf8','strict')
   if len(character)!=1 or 0xd800<=ord(character)<=0xdfff:raise ValueError('single_scalar_label')
   match=re.fullmatch(rb'trn_(UJI|UPV)_W([0-9]{2})-(01|02)',tokens[2][0])
   if match is None:raise ValueError('TRAIN_session')
   site=match[1].decode('ascii');writer=int(match[2]);repetition=int(match[3])
   if writer not in sites or sites[writer]!=site:raise ValueError('TRAIN_writer_declaration')
   header=dict(character=character,codepoint=ord(character),UTF8_hex=tokens[1][0].hex(),role='trn',site=site,writer_number=writer,repetition=repetition,WORD_span=[tokens[0][1],tokens[0][2]],character_span=[tokens[1][1],tokens[1][2]],session_span=[tokens[2][1],tokens[2][2]])
   cursor+=1
   if cursor>=len(lines):raise ValueError('missing_NUMSTROKES')
   frame,tokens=lex(cursor);frames.append(frame)
   if len(tokens)!=2 or tokens[0][0]!=b'NUMSTROKES':raise ValueError('NUMSTROKES_arity')
   count=unsigned(tokens[1][0],5);count_lexeme=tokens[1][0].decode('ascii');count_span=[tokens[1][1],tokens[1][2]];marker_span=[tokens[0][1],tokens[0][2]];cursor+=1;strokes=[]
   for _ in range(count):
    if cursor>=len(lines):raise ValueError('missing_POINTS')
    frame,tokens=lex(cursor);frames.append(frame)
    if len(tokens)<3 or tokens[0][0]!=b'POINTS'or tokens[2][0]!=b'#':raise ValueError('POINTS_prefix')
    n=unsigned(tokens[1][0],100000)
    if len(tokens)!=3+2*n:raise ValueError('POINTS_arity')
    points=[]
    for j in range(n):
     x,xs,xe=tokens[3+2*j];y,ys,ye=tokens[4+2*j];points.append([integer(x),integer(y),x.decode('ascii'),y.decode('ascii'),xs,xe,ys,ye])
    strokes.append(dict(point_count=n,count_lexeme=tokens[1][0].decode('ascii'),count_span=[tokens[1][1],tokens[1][2]],POINTS_span=[tokens[0][1],tokens[0][2]],hash_span=[tokens[2][1],tokens[2][2]],points=points));cursor+=1
   row=dict(ordinal=ordinal,start=start,end=frames[-1]['end'],header=header,lines=frames,stroke_count=count,stroke_count_lexeme=count_lexeme,stroke_count_span=count_span,NUMSTROKES_span=marker_span,strokes=strokes)
  except (ValueError,UnicodeError)as e:raise Refusal(str(e),start)
  yield row;ordinal+=1
