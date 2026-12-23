"""Email-library MIME interpretation plus strict admission checks."""
import re
from email.message import Message
def decide(status,pairs):
 def no(s):return dict(status=s,MIME=None,codec=None,charset_assumed=None,declared_length=None)
 if type(status)is not int:return no('NOT_READY_STATUS')
 if type(pairs)is not list or len(pairs)>512:return no('NOT_READY_HEADER_SCHEMA')
 h={}
 for row in pairs:
  if type(row)is not list or len(row)!=2 or any(type(x)is not str for x in row)or not re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+",row[0])or any(c in row[1]for c in ['\r','\n','\x00']):return no('NOT_READY_HEADER_SCHEMA')
  h.setdefault(row[0].lower(),[]).append(row[1])
 critical=['content-type','content-encoding','content-length','transfer-encoding']
 if any(len(h.get(k,[]))>1 for k in critical):return no('NOT_READY_HEADER_DUPLICATE')
 if status!=200:return no('NOT_READY_STATUS')
 value=h.get('content-type',[''])[0]
 if any(ord(c)>127 for c in value):return no('NOT_READY_MIME')
 msg=Message();msg['content-type']=value;MIME=msg.get_content_type().lower()
 if MIME not in ['text/html','application/xhtml+xml']or not value.strip():return no('NOT_READY_MIME')
 if '\\'in value or value.count('"')%2 or re.search(r'charset\s*\*',value,re.I):return no('NOT_READY_CHARSET')
 parameters=msg.get_params(header='content-type',failobj=[]);charsets=[v for k,v in parameters[1:]if k.lower()=='charset']
 if len(charsets)>1:return no('NOT_READY_CHARSET')
 charset=charsets[0]if charsets else None;codecs={'utf-8':'utf-8','iso-8859-1':'iso8859-1','windows-1252':'cp1252'}
 if charset is not None and(type(charset)is not str or charset.lower()not in codecs):return no('NOT_READY_CHARSET')
 encoding=h.get('content-encoding',['identity'])[0].strip().lower()
 if encoding!='identity':return no('NOT_READY_ENCODING')
 transfer=h.get('transfer-encoding',[''])[0].strip().lower()
 if transfer not in ['','chunked']or transfer and 'content-length'in h:return no('NOT_READY_LENGTH')
 length=None
 if 'content-length'in h:
  raw=h['content-length'][0].strip()
  if not re.fullmatch('[0-9]{1,20}',raw):return no('NOT_READY_LENGTH')
  length=int(raw)
  if length>2**20:return no('NOT_READY_LENGTH')
 return dict(status='HEADER_READY',MIME=MIME,codec='utf-8'if charset is None else codecs[charset.lower()],charset_assumed=charset is None,declared_length=length)
