"""Bounded original-archive member acquisition with a shared immutable-attempt ledger."""
from pathlib import Path,PurePosixPath
from datetime import datetime,timezone
import subprocess,re
from src.corpus.zip_ranges import local_header,member
from tools.run_positional_inventory import dump,sha

class MemberAcquirer:
 def __init__(self,raw,ledger_path,url,total,max_requests=16,max_body_bytes=16000000):
  self.raw=Path(raw);self.raw.mkdir(parents=True,exist_ok=False);self.path=Path(ledger_path);self.url=url;self.total=total;self.max_requests=max_requests;self.max_bytes=max_body_bytes;self.ledger=dict(started_utc=datetime.now(timezone.utc).isoformat(),attempts=[],members=[],body_bytes=0,reserved_request_bytes=0,status='registered_route',logical_requests_cap=max_requests,body_cap=max_body_bytes,normal_TLS=True);dump(self.path,self.ledger)
 def request(self,stem,start,end):
  n=end-start+1
  if not re.fullmatch(r'[A-Za-z0-9_-]+',stem) or not 0<=start<=end<self.total or n>10000000 or len(self.ledger['attempts'])>=self.max_requests or self.ledger['reserved_request_bytes']+n>self.max_bytes:raise ValueError('request safety/budget gate failed')
  body=self.raw/(stem+'.bin');headers=self.raw/(stem+'.headers');assert not body.exists() and not headers.exists();rec=dict(stem=stem,range=[start,end],byte_cap=n,URL=self.url,started_utc=datetime.now(timezone.utc).isoformat());self.ledger['attempts'].append(rec);self.ledger['reserved_request_bytes']+=n;dump(self.path,self.ledger)
  try:
   q=subprocess.run(['curl.exe','--location','--max-redirs','5','--range',f'{start}-{end}','--max-time','45','--connect-timeout','15','--max-filesize',str(n),'--silent','--show-error','--dump-header',str(headers),'--output',str(body),'--write-out','%{http_code} %{url_effective}',self.url],capture_output=True,text=True,timeout=55);rec.update(exit_code=q.returncode,response=q.stdout,error=q.stderr)
  except Exception as e:rec['error']=repr(e)
  for key,p in [('body',body),('headers',headers)]:
   if p.exists():rec[key]=dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p))
  self.ledger['body_bytes']+=rec.get('body',{}).get('bytes',0);rec['finished_utc']=datetime.now(timezone.utc).isoformat();dump(self.path,self.ledger)
  if rec.get('exit_code')!=0 or not rec.get('response','').startswith('206 ') or not body.exists() or body.stat().st_size!=n:raise ValueError('range acquisition failed; preserve and stop')
  text=headers.read_text(encoding='utf-8');cr=re.findall(r'(?im)^content-range:\s*bytes ([0-9]+)-([0-9]+)/([0-9]+)',text);rec['response_header_blocks']=len(re.findall(r'(?im)^HTTP/\S+\s+\d{3}',text));dump(self.path,self.ledger)
  if not cr or tuple(map(int,cr[-1]))!=(start,end,self.total):raise ValueError('exact Content-Range failed; preserve and stop')
  return body.read_bytes()
 def acquire(self,entry,stem):
  name=PurePosixPath(entry['path'])
  if name.is_absolute() or '..' in name.parts or '\\' in entry['path'] or ':' in entry['path'] or not entry['path'].startswith('BiblIA_dataset/') or name.suffix not in ('.xml','.jpg') or not 0<entry['bytes']<20000000 or not 0<entry['compressed_bytes']<10000000:raise ValueError('member safety/cap failed')
  h=self.request(stem+'_header',entry['offset'],entry['offset']+29);n,extra=local_header(h,entry);expected=len(entry['path'].encode('utf-8' if entry['flags']&2048 else 'cp437'))
  if n!=expected or extra>65535:raise ValueError('local name/extra failed')
  start=entry['offset']+30;p=self.request(stem+'_payload',start,start+n+extra+entry['compressed_bytes']-1);data=member(h,p,entry);out=self.raw/(stem+name.suffix);out.write_bytes(data);rec=dict(entry=entry,path=out.as_posix(),bytes=len(data),sha256=sha(out),CRC32_verified=entry['crc32'],acquired_utc=datetime.now(timezone.utc).isoformat(),stem=stem);self.ledger['members'].append(rec);dump(self.path,self.ledger);return rec
 def finish(self,status,error=None):self.ledger.update(status=status,finished_utc=datetime.now(timezone.utc).isoformat(),error=error);dump(self.path,self.ledger)
