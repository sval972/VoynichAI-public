from pathlib import Path
import sys,json,copy,io as bytesio,http.client,unittest.mock as mock
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from PIL import Image
from tools import E1081_io as io
from tools.E1081_driver import run
from tools import E1081_transport as tr
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);s=dict(io.read(io.SPEC),url=io.read(io.SPEC)['targets'][0]['url']);checks=0
def check(v):
    global checks
    assert v;checks+=1
def jpeg(mode='RGB',size=(16,12)):
    im=Image.new(mode,size,128 if mode=='L'else(10,90,200));buf=bytesio.BytesIO();im.save(buf,format='JPEG');return buf.getvalue()
good=jpeg();png=bytesio.BytesIO();Image.new('RGB',(16,12)).save(png,format='PNG');gif=bytesio.BytesIO();Image.new('RGB',(16,12)).save(gif,format='GIF',save_all=True,append_images=[Image.new('RGB',(16,12),'red')],duration=1,loop=0)
cases=[('rgb',good,[16,12],True),('gray',jpeg('L'),[16,12],True),('png',png.getvalue(),[16,12],False),('gif_multiframe',gif.getvalue(),[16,12],False),('wrong_geometry',good,[17,12],False),('missing_EOI',good[:-2],[16,12],False),('post_EOI_garbage',good+b'X',[16,12],False),('corrupt_header',b'\xff\xd8OWNED\xff\xd9',[16,12],False)]
cases += [('english_geometry',jpeg(size=(875,1024)),[875,1024],True),('charactery_geometry',jpeg(size=(904,1024)),[904,1024],True),('pixel_cap',jpeg(size=(2100,2000)),[2100,2000],False)]
for i,(name,data,dims,want)in enumerate(cases):
    folder=root+'/decode_'+str(i);io.local(folder).mkdir();source=folder+'/owned.bin';io.local(source).open('xb').write(data);c=dict(source=source,source_bytes=len(data),source_SHA256=io.sha(source),expected_dimensions=dims);config=folder+'/config.json';io.write(config,c);a=run(config,folder+'/run',True);check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']);check(a['primary']is True if want else a['primary']is None);check(a['complete_common_contracts_identical'])
    if want:check(a['common']==dict(format='JPEG',dimensions=dims,frame_count=1,admitted=True))
for i,fault in enumerate([r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
    folder=root+'/flow_'+str(i);io.local(folder).mkdir();source=folder+'/owned.jpg';io.local(source).open('xb').write(good);role,f=fault.split(':');c=dict(source=source,source_bytes=len(good),source_SHA256=io.sha(source),expected_dimensions=[16,12],faults={role:f});config=folder+'/config.json';io.write(config,c);a=run(config,folder+'/run',True);check(a['all_owned_children_ended'])
    if f=='disagreement':check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']=='DECODER_CONTRACT_DISAGREEMENT'and a['primary']is None)
    else:check(a['P0']!='PASS_SCOPED_PROVENANCE')
class Sock:
    def __init__(self,data):self.f=bytesio.BytesIO(data)
    def makefile(self,*a,**k):return self.f
def response(data=b'AB',headers=b'Content-Type: image/jpeg\r\n',status=b'200 OK'):
    r=http.client.HTTPResponse(Sock(b'HTTP/1.1 '+status+b'\r\n'+headers+b'\r\n'+data));r.begin();r.url=s['url'];return r
class Opener:
    def __init__(self,r):self.r=r;self.calls=0
    def open(self,req,timeout):self.calls+=1;check(req.full_url==s['url']and req.get_method()=='GET'and timeout==s['socket_seconds']);return self.r
n=0
def transfer(r,spec=s,clock=lambda:0):
    global n
    p=root+'/transfer_'+str(n)+'.bin';n+=1;op=Opener(r);m=tr.acquire(spec,io.local(p),op,clock);check(op.calls==1)
    if m['entity']is None:check(m['explicit_read_calls']==0 and not io.local(p).exists())
    else:check(io.sha(p)==m['entity']['sha256'])
    return m,p
for headers in [b'',b'Content-Type: application/json\r\n',b'Content-Type: image/jpeg; charset=utf-8\r\n',b'Content-Type: image/jpeg\r\nContent-Type: image/jpeg\r\n',b'Content-Type: image/jpeg\r\nContent-Encoding: gzip\r\n',b'Content-Type: image/jpeg\r\nContent-Length: 2097153\r\n',b'Content-Type: image/jpeg\r\nTransfer-Encoding: chunked\r\nContent-Length: 2\r\n']:
    r=response(headers=headers);r.read1=lambda n:(_ for _ in ()).throw(AssertionError('Refused header read body'));m,p=transfer(r);check(m['body_status']=='HEADER_OR_STATUS_REFUSAL')
small=dict(s,body_cap=8,chunk_size=3)
for data,status in [(b'12345678','COMPLETE'),(b'123456789','OVER_CAP')]:m,p=transfer(response(data),small);check(m['body_status']==status and io.local(p).read_bytes()==data)
m,p=transfer(response(b'AB',b'Content-Type: image/jpeg\r\nContent-Length: 5\r\n'),small);check(m['body_status']=='RETAINED_NOT_ADMITTED')
m,p=transfer(response(b'2\r\nAB\r\n4\r\nX',b'Content-Type: image/jpeg\r\nTransfer-Encoding: chunked\r\n'),small);check(m['body_status']=='RETAINED_NOT_ADMITTED'and io.local(p).read_bytes()==b'ABX'and m['entity']['error_graphs'])
ticks=iter([0,0,21,21,21]);m,p=transfer(response(b'AB'),small,lambda:next(ticks,21));check(m['body_status']=='DEADLINE'and io.local(p).read_bytes()==b'AB')
with mock.patch.object(Path,'open',side_effect=OSError('Owned preservation failure')):
    try:tr.retain_response(response(),io.local(root+'/absent_diskfail.bin'),small,None,lambda:0);raised=False
    except OSError:raised=True
    check(raised)
whole=b'OWNED WHOLE ASCII\n'
for v,want in [(dict(exit_code=0,output=whole.decode()),True),(dict(exit_code=True,output=whole.decode()),False),(dict(exit_code=1,output=whole.decode()),False),(dict(exit_code=0,output=whole.decode()[:-1]),False),(dict(exit_code=0,output=whole.decode(),session_id=3),False)]:
    try:got=io.exact_return(v,whole)
    except Exception:got=False
    check(got is want)
check(len(io.render(dict(P0='OWNED',status='OWNED',primary=True,target_summaries=[],distinct_retained_source_bytes=True)))<=s['view_cap'])
runtime=io.runtime();check(any(x['path'].endswith('System.Drawing.Common.dll')for x in runtime)and any('PIL/'in x['path']or'PIL\\'in x['path']for x in runtime))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1081*')if p.is_file()and p.suffix in ['.py','.ps1']]+['src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','tools/E1010_process_tree_v2.py',io.SPEC]
io.write('data/metadata/E1081_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,owned_decoder_cases=len(cases),both_position_faults=16,actual_source_requests=0,actual_source_decodes=0,human_pixel_views=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1081 owned real Pillow/GDI+ decoder/stream/header/preservation/process/receipt qualification PASS; actual image untouched.')
