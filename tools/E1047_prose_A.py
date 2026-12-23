import re,json,hashlib
HEADER=re.compile(rb'[ \t]*WORD[ \t]+[^ \t\r\n\v\f]+[ \t]+(?:trn|tst)_(?:UJI|UPV)_W[0-9]{2}-(?:01|02)[ \t]*')
POINTS=re.compile(rb'[ \t]*POINTS[ \t]+[0-9]+[ \t]+#(?:[ \t]|$)')
def example(raw):
 for line in raw.split(b'\n'):
  if line.endswith(b'\r'):line=line[:-1]
  if HEADER.fullmatch(line)is not None or POINTS.match(line)is not None:return True
 return False
def quote(text):return(json.dumps(text,ensure_ascii=True)+'\n').encode('ascii')
def project(raw,p):
 f=dict(status='CENSORED_RAW',raw_bytes=len(raw),raw_SHA256=hashlib.sha256(raw).hexdigest(),record_example_detected=None,source_scalars=None,quoted_bytes=None,quoted_SHA256=None,source_text=None,quoted_ascii=None)
 if len(raw)>p['source_cap']:return f
 detected=example(raw);f['record_example_detected']=detected
 if detected:f['status']='REFUSED_RECORD_EXAMPLE';return f
 try:text=raw.decode('utf8','strict')
 except UnicodeError:f['status']='UNSUPPORTED_UTF8';return f
 f['source_scalars']=len(text)
 if any((ord(c)<32 or 127<=ord(c)<=159)and ord(c)not in [9,10,12,13]for c in text):f['status']='UNSUPPORTED_CONTROL';return f
 view=quote(text);f['quoted_bytes']=len(view);f['quoted_SHA256']=hashlib.sha256(view).hexdigest()
 if len(view)>p['quoted_view_cap']:f['status']='CENSORED_QUOTED_VIEW';return f
 assert json.loads(view)==text and text.encode('utf8')==raw;f.update(status='COMPLETE',source_text=text,quoted_ascii=view.decode('ascii'));return f
