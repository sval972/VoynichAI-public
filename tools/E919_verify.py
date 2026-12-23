from tools import E919_io as io
from tools.E919_geometry_reference import plan,agree
from tools.E911_reference import png
import hashlib,math
from email.message import Message
def acquisition(folder,source,terminal):
 a=io.read(folder+'/acquisition.json');t=io.read(terminal)
 assert t['returncode']==0 and t['child_ended']and not t['timeout']and a['pid']==t['child_pid']and a['parent_pid']==t['parent_pid']
 assert a['request_attempts']==1 and a['URL']==io.read(io.REG)['URL']
 path=io.local(source);b=path.read_bytes()if path.exists()else None
 assert a['retained_entity_bytes']==(len(b)if b is not None else 0)and a['retained_entity_SHA256']==(hashlib.sha256(b).hexdigest()if b is not None else None)
 if a['success']:
  assert b is not None and 0<len(b)<=16*2**20 and b[:5]==b'%PDF-'and a['EOF']and a['status']==200 and a['resolved_url']==a['URL']and a['stream_SHA256']==hashlib.sha256(b).hexdigest()and a['entity_bytes']==len(b)
  h=io.read(folder+'/response_headers.json');assert h['status']==200 and h['resolved_url']==a['URL']
  headers=Message()
  for key,value in h['headers']:headers[key]=value
  assert headers.get_content_type()in ['application/pdf','application/octet-stream']and headers.get('Content-Encoding','identity').casefold()in ['','identity']
  lengths=headers.get_all('Content-Length',[]);assert len(lengths)<=1
  if lengths:assert lengths[0].isascii()and lengths[0].isdigit()and int(lengths[0])==len(b)
 return dict(eligible=a['success'],retained_bytes=a['retained_entity_bytes'],retained_SHA256=a['retained_entity_SHA256'],all_owned_children_ended=True)
def work(source,out):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==end['source_SHA256']==io.sha(source)and end['all_owned_children_ended']
 for row in end['stages']:
  t=io.read(row['terminal']);assert t['child_ended']and t['parent_pid']==start['parent_pid']
  expected={'pypdf':[io.BUNDLED,'-B','-X','utf8','tools/E919_pdf_worker.py',source,out+'/pypdf.json'],
   'pdfinfo':[io.PDFINFO,'-f','1','-l','4','-box',str(io.local(source))],
   'renderer':[io.RENDERER,'-f','1','-l','4','-r','144','-png',str(io.local(source)),str(io.local(out+'/pages/page'))],
   'png':[io.BUNDLED,'-B','-X','utf8','tools/E919_png_worker.py',out]}
  assert t['command']==expected[row['label']]
  for kind in ['stdout','stderr']:
   h=t[kind+'_raw'];assert io.sha(h['path'])==h['sha256']and io.local(h['path']).stat().st_size==h['bytes']
 if not end['ready']:
  assert end['state']in ['NOT_READY_PDF_CONTRACT','NOT_READY_FRAME_CONTRACT','PARTIAL_REQUIRED_STAGE'];return dict(ready=False,state=end['state'],pages=[],all_owned_children_ended=True)
 assert [x['label']for x in end['stages']]==['pypdf','pdfinfo','renderer','png']
 for row in end['stages']:
  t=io.read(row['terminal']);assert t['returncode']==0 and not t['timeout']and not t.get('output_cap_exceeded',False)
 a=io.read(out+'/pypdf.json');g=io.read(out+'/geometry.json');assert a['ready']and a['source_SHA256']==io.sha(source)
 b=plan(io.local(out+'/pdfinfo_stdout.bin').read_bytes().decode('utf8',errors='strict'));assert g['reference']==b and agree(g['producer'],b)
 assert a['value']['page_count']==b['page_count']and len(a['value']['pages'])==4
 for x,y in zip(a['value']['pages'],b['pages']):
  assert x['PDF_page']==y['PDF_page']and x['rotation']==0 and x['UserUnit']==1
  assert all(abs(s-t)<=.0051 for s,t in zip(x['MediaBox'],y['MediaBox']))and [math.ceil(2*v)for v in x['MediaBox'][2:]]==y['pixels']
 pad=len(str(b['page_count']));rows=[]
 for row in b['pages']:
  name=out+'/pages/page-'+str(row['PDF_page']).zfill(pad)+'.png';rows.append(dict(PDF_page=row['PDF_page'],**png(name,row['pixels'])))
 assert io.read(out+'/frames.json')==dict(ready=True,pages=rows)
 assert sorted(p.name for p in io.local(out+'/pages').iterdir())==['page-'+str(n).zfill(pad)+'.png'for n in range(1,5)]and sum(x['bytes']for x in rows)<=24*2**20
 return dict(ready=True,state='READY_FIXED_VIEWS',pages=rows,all_owned_children_ended=True)
