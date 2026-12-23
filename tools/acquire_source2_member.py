"""Bounded acquisition of the single E151 public archive member into a new raw folder."""
from pathlib import Path
from datetime import datetime,timezone
import subprocess,re,sys
sys.path.insert(0,str(Path.cwd()))
from src.corpus.zip_ranges import local_header,member
from tools.run_positional_inventory import load,dump,sha

def acquire(recipe,raw,status_path):
 raw=Path(raw);raw.mkdir(parents=True,exist_ok=False);attempts=[];status=dict(started_utc=datetime.now(timezone.utc).isoformat(),attempts=attempts,route='E151 exact original archive member',finished=False)
 dump(status_path,status)
 def request(name,first,last):
  assert len(attempts)<2;cap=last-first+1;assert 0<cap<=recipe['max_payload_bytes'];body=raw/(name+'.bin');headers=raw/(name+'.headers');record=dict(name=name,range=[first,last],byte_cap=cap,started_utc=datetime.now(timezone.utc).isoformat(),URL=recipe['url']);attempts.append(record);dump(status_path,status)
  try:
   q=subprocess.run(['curl.exe','--location','--range',f'{first}-{last}','--max-time','45','--connect-timeout','15','--max-filesize',str(cap),'--silent','--show-error','--dump-header',str(headers),'--output',str(body),'--write-out','%{http_code} %{url_effective}',recipe['url']],capture_output=True,text=True,timeout=55);record.update(exit_code=q.returncode,response=q.stdout,error=q.stderr)
  except Exception as e:record['error']=repr(e)
  for k,p in [('body',body),('headers',headers)]:
   if p.exists():record[k]=dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p))
  record['finished_utc']=datetime.now(timezone.utc).isoformat();dump(status_path,status)
  assert record.get('exit_code')==0 and record.get('response','').startswith('206 ') and body.stat().st_size==cap,'Acquisition failed; route stops with raw evidence'
  content=re.findall(r'(?im)^content-range:\s*bytes ([0-9]+)-([0-9]+)/([0-9]+)',headers.read_text(encoding='utf-8',errors='strict'));assert content and tuple(map(int,content[-1]))==(first,last,recipe['archive_total_bytes']),'Content-Range mismatch; route stops'
  return body.read_bytes()
 header=request('sample2_local_header',*recipe['header_range']);n,extra=local_header(header,recipe['entry']);assert n==recipe['expected_local_name_bytes'] and extra<=recipe['max_extra_bytes'];start=recipe['entry']['offset']+30;end=start+n+extra+recipe['entry']['compressed_bytes']-1;payload=request('sample2_compressed_member',start,end);image=member(header,payload,recipe['entry']);out=raw/'biblia_sample2.jpg';out.write_bytes(image);status.update(finished=True,finished_utc=datetime.now(timezone.utc).isoformat(),image=dict(path=out.as_posix(),bytes=len(image),sha256=sha(out)),local_name_bytes=n,extra_bytes=extra,CRC32_verified=recipe['source_crc32']);dump(status_path,status);return out
