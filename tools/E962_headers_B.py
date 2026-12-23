"""Separate manual critical-header and MIME parameter interpretation."""
import string
def decide(status,pairs):
 def no(s):return {'status':s,'MIME':None,'codec':None,'charset_assumed':None,'declared_length':None}
 if type(status)!=int:return no('NOT_READY_STATUS')
 if type(pairs)!=list or len(pairs)>512:return no('NOT_READY_HEADER_SCHEMA')
 fields={};allowed=set(string.ascii_letters+string.digits+"!#$%&'*+-.^_`|~")
 for row in pairs:
  if type(row)!=list or len(row)!=2 or type(row[0])!=str or type(row[1])!=str or not row[0]or any(ch not in allowed for ch in row[0])or any(ch in '\r\n\x00'for ch in row[1]):return no('NOT_READY_HEADER_SCHEMA')
  key=row[0].lower();fields.setdefault(key,[]).append(row[1])
 for key in ['content-type','content-encoding','content-length','transfer-encoding']:
  if len(fields.get(key,[]))>1:return no('NOT_READY_HEADER_DUPLICATE')
 if status!=200:return no('NOT_READY_STATUS')
 value=fields.get('content-type',[''])[0]
 if any(ord(ch)>127 for ch in value):return no('NOT_READY_MIME')
 pieces=[];part='';quoted=False
 for ch in value:
  if ch=='"':quoted=not quoted
  if ch==';'and not quoted:pieces.append(part);part=''
  else:part+=ch
 pieces.append(part);MIME=pieces[0].strip().lower()
 if MIME not in ['text/html','application/xhtml+xml']:return no('NOT_READY_MIME')
 if '\\'in value or quoted:return no('NOT_READY_CHARSET')
 charsets=[]
 for item in pieces[1:]:
  key,sep,v=item.partition('=');key=key.strip().lower()
  if key.startswith('charset')and '*'in key:return no('NOT_READY_CHARSET')
  if key=='charset':
   v=v.strip()
   if len(v)>=2 and v[0]==v[-1]=='"':v=v[1:-1]
   charsets.append(v.lower()if sep else '')
 if len(charsets)>1:return no('NOT_READY_CHARSET')
 charset=charsets[0]if charsets else None;codecmap={'utf-8':'utf-8','iso-8859-1':'iso8859-1','windows-1252':'cp1252'}
 if charset is not None and charset not in codecmap:return no('NOT_READY_CHARSET')
 if fields.get('content-encoding',['identity'])[0].strip().lower()!='identity':return no('NOT_READY_ENCODING')
 transfer=fields.get('transfer-encoding',[''])[0].strip().lower()
 if transfer not in ['','chunked']or transfer!=''and 'content-length'in fields:return no('NOT_READY_LENGTH')
 length=None
 if 'content-length'in fields:
  token=fields['content-length'][0].strip()
  if len(token)not in range(1,21)or any(c not in string.digits for c in token):return no('NOT_READY_LENGTH')
  length=0
  for ch in token:length=10*length+ord(ch)-48
  if length>1048576:return no('NOT_READY_LENGTH')
 return {'status':'HEADER_READY','MIME':MIME,'codec':'utf-8'if charset is None else codecmap[charset],'charset_assumed':charset is None,'declared_length':length}
