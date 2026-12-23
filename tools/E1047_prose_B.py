import hashlib
def fields(line):
 result=[];i=0
 while i<len(line):
  while i<len(line)and line[i]in [9,32]:i+=1
  if i==len(line):break
  start=i
  while i<len(line)and line[i]not in [9,32]:i+=1
  result.append(line[start:i])
 return result
def session(token):
 parts=token.split(b'_')
 if len(parts)!=3 or parts[0]not in [b'trn',b'tst']or parts[1]not in [b'UJI',b'UPV']:return False
 s=parts[2];return len(s)==6 and s[:1]==b'W'and all(48<=c<=57 for c in s[1:3])and s[3:4]==b'-'and s[4:]in [b'01',b'02']
def example(raw):
 start=0
 while start<=len(raw):
  end=raw.find(b'\n',start);end=len(raw)if end<0 else end;line=raw[start:end]
  if line[-1:]==b'\r':line=line[:-1]
  tokens=fields(line)
  if len(tokens)==3 and tokens[0]==b'WORD'and tokens[1]and not any(c in [9,10,11,12,13,32]for c in tokens[1])and session(tokens[2]):return True
  if len(tokens)>=3 and tokens[0]==b'POINTS'and tokens[1]and all(48<=c<=57 for c in tokens[1])and tokens[2]==b'#':return True
  if end==len(raw):break
  start=end+1
 return False
def decode(raw):
 out=[];i=0
 while i<len(raw):
  first=raw[i]
  if first<128:width=1;value=first;minimum=0
  elif 194<=first<=223:width=2;value=first&31;minimum=128
  elif 224<=first<=239:width=3;value=first&15;minimum=2048
  elif 240<=first<=244:width=4;value=first&7;minimum=65536
  else:raise ValueError('UTF8 initial byte')
  if i+width>len(raw):raise ValueError('UTF8 truncated')
  for b in raw[i+1:i+width]:
   if not 128<=b<=191:raise ValueError('UTF8 continuation')
   value=64*value+(b-128)
  if value<minimum or value>1114111 or 55296<=value<=57343:raise ValueError('UTF8 scalar')
  out.append(chr(value));i+=width
 return ''.join(out)
def quote(text):
 pieces=['"'];short={8:'\\b',9:'\\t',10:'\\n',12:'\\f',13:'\\r'}
 for c in text:
  n=ord(c)
  if c=='"':pieces.append('\\"')
  elif c=='\\':pieces.append('\\\\')
  elif n in short:pieces.append(short[n])
  elif 32<=n<=126:pieces.append(c)
  elif n<=65535:pieces.append('\\u'+format(n,'04x'))
  else:
   v=n-65536;pieces.append('\\u'+format(55296+(v>>10),'04x')+'\\u'+format(56320+(v&1023),'04x'))
 pieces.append('"\n');return ''.join(pieces).encode('ascii')
def project(raw,p):
 f=dict(status='CENSORED_RAW',raw_bytes=len(raw),raw_SHA256=hashlib.sha256(raw).hexdigest(),record_example_detected=None,source_scalars=None,quoted_bytes=None,quoted_SHA256=None,source_text=None,quoted_ascii=None)
 if len(raw)>p['source_cap']:return f
 f['record_example_detected']=example(raw)
 if f['record_example_detected']:f['status']='REFUSED_RECORD_EXAMPLE';return f
 try:text=decode(raw)
 except ValueError:f['status']='UNSUPPORTED_UTF8';return f
 f['source_scalars']=len(text)
 for c in text:
  n=ord(c)
  if(n<32 or 127<=n<=159)and n not in [9,10,12,13]:f['status']='UNSUPPORTED_CONTROL';return f
 view=quote(text);f['quoted_bytes']=len(view);f['quoted_SHA256']=hashlib.sha256(view).hexdigest()
 if len(view)>p['quoted_view_cap']:f['status']='CENSORED_QUOTED_VIEW';return f
 f['status']='COMPLETE';f['source_text']=text;f['quoted_ascii']=view.decode('ascii');return f
