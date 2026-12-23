from pathlib import Path
import sys,copy,json,math,ast
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E827_io as io,E827_model as p,E827_reference as q
from tools.E827_fixture import build
O=io.BASE+'/qualification_v3';io.local(O).mkdir(parents=True,exist_ok=False);cases=[]
for i,(matrix,width,height) in enumerate([([72,0,0,72,0,0],100,100),([0,72,-72,0,17,29],100,100),([-72,0,0,72,0,0],100,100),([2,0,1,3,0,0],100,100),([144,0,0,72,0,0],600,300)]):
 a=p.axes(matrix);b=p.sampling(width,height,matrix);c,d=q.metrics(matrix,width,height);assert all(abs(x-y)<1e-9 for x,y in zip(a+b,c+d));cases.append('matrix-sampling-'+str(i))
result=p.multiply(p.multiply((2,0,0,1,17,19),(0,2,-3,0,11,13)),(18,0,0,12,5,7));assert result==(0,36,-72,0,-3,42);cases.append('noncommuting-transform-generator-truth')
for i,(m,w,h) in enumerate([([1,0,0,1,0],100,100),([0,0,0,1,0,0],100,100),([1,0,0,1,0,0],True,100),([1,0,0,1,0,0],0,100),([1,0,0,1,0,0],100.5,100),([True,0,0,1,0,0],100,100),([float('nan'),0,0,1,0,0],100,100)]):
 for fun in [lambda:p.sampling(w,h,m),lambda:q.metrics(m,w,h)]:
  try:fun()
  except (ValueError,TypeError):pass
  else:raise AssertionError('invalid metadata geometry accepted')
 cases.append('invalid-metadata-'+str(i))
from pypdf.generic import DecodedStreamObject,NameObject
obj=DecodedStreamObject();obj[NameObject('/Subtype')]=NameObject('/Image');obj.set_data(b'fixture')
with p.no_image_decode() as count:
 try:obj.get_data()
 except p.Unsupported:pass
 else:raise AssertionError('pypdf image decode allowed')
 assert count['image_decode_attempts']==1
cases.append('pypdf-image-decode-trap')
from pdfminer.pdftypes import PDFStream
from pdfminer.psparser import LIT
obj=PDFStream({'Subtype':LIT('Image')},b'fixture')
with q.no_image_decode() as count:
 try:obj.get_data()
 except q.Unsupported:pass
 else:raise AssertionError('pdfminer image decode allowed')
 assert count['image_decode_attempts']==1
cases.append('pdfminer-image-decode-trap')
big=b'x'*1048577
for label,context,obj in [('pypdf',p.no_image_decode,DecodedStreamObject()),('pdfminer',q.no_image_decode,PDFStream({},big))]:
 if label=='pypdf':obj.set_data(big)
 with context():
  try:obj.get_data()
  except ValueError:pass
  else:raise AssertionError('nonimage decompression cap not enforced')
 cases.append(label+'-stream-cap-after-decompression')
try:io.write(O+'/oversized.json',{'SYNTHETIC':'x'*1048576})
except ValueError:pass
else:raise AssertionError('JSON cap not enforced before write')
assert not io.local(O+'/oversized.json').exists();cases.append('JSON-cap-before-exclusive-write')
assert io.inline_text(b'ok')==('ok',True,False) and io.inline_text(b'x'*1048577)==(None,None,True);cases.append('oversized-inline-omitted-not-raw-output')
try:io.small(dict(stdout_raw=dict(bytes=1048577),stderr_raw=dict(bytes=0)))
except ValueError:pass
else:raise AssertionError('post-return pipe cap not checked')
cases.append('synthetic-pipe-size-receipt-refusal')
processes=[]
for name,code,timeout,rc,timed in [('success','print("ok")',10,0,False),('failure','raise SystemExit(7)',10,7,False),('timeout','import time;time.sleep(30)',.2,None,True)]:
 x=io.owned([io.BUNDLED,'-c',code],O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);processes.append(name)
stages=[]
for mode in ['valid','nested','unsupported','tampered-output']:
 folder=O+'/'+mode;io.local(folder).mkdir();source=folder+'/fixture.pdf';truth=build(io.local(source),'valid' if mode=='tampered-output' else mode);io.write(folder+'/generator_truth.json',truth);output=folder+'/producer.json'
 x=io.owned([io.BUNDLED,'-X','utf8','tools/E827_producer_child.py',source,output],folder+'/producer',30);io.write(folder+'/producer_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0
 value=io.read(output);assert q.internally_consistent(value) and value['image_decode_attempts']==0
 if mode!='unsupported':
  assert value['status']=='READY' and all(abs(a-b)<1e-6 for row,expected in zip(value['images'],truth['expected_PPI']) for a,b in zip(row['effective_ppi'],expected)) and len(value['images'])==len(truth['expected_PPI'])
  assert all(row['object_id'][0]!=truth['object_ids']['unused'] for row in value['images'])
 else:assert value['status']=='UNKNOWN' and value['reason']=='SINGULAR_TRANSFORM'
 if mode=='valid':
  for name in ['empty-axis','boolean-width','bad-object','bad-occurrence','wrong-ppi','false-view-claim','missing-page','ready-with-error']:
   z=copy.deepcopy(value)
   if name=='empty-axis':z['images'][0]['axis_points']=[]
   elif name=='boolean-width':z['images'][0]['width']=True
   elif name=='bad-object':z['images'][0]['object_id']=[False,0]
   elif name=='bad-occurrence':z['images'][0]['occurrence']=3
   elif name=='wrong-ppi':z['images'][0]['effective_ppi']=[999,999]
   elif name=='false-view-claim':z['no_pixel_arrays_or_text_operands_used']=False
   elif name=='missing-page':z['pages'].pop()
   else:z['reason']='ERROR'
   assert not q.internally_consistent(z);cases.append('metadata-mutant-'+name)
 if mode=='tampered-output':
  io.write(folder+'/unmodified_producer.json',value);value['images'][0]['effective_ppi']=[999,999];io.local(output).write_bytes((json.dumps(value,indent=2)+'\n').encode('utf8'))
 ref=folder+'/reference.json';check=folder+'/check.json'
 y=io.owned([io.BUNDLED,'-X','utf8','tools/E827_reference_child.py',source,output,ref,check],folder+'/reference',30);io.write(folder+'/reference_supervisor.json',y);assert y['child_ended'] and not y['timeout'] and (y['returncode']==0)==(mode!='tampered-output')
 if mode!='tampered-output':
  result=io.read(check);assert result['P1']==('SOURCE_SAMPLING_PARTIAL_OR_UNKNOWN' if mode=='unsupported' else 'SOURCE_IMAGE_METADATA_RECONCILED')
  assert io.read(ref)['image_decode_attempts']==0
 stages.append(dict(mode=mode,actual_producer_and_reference_subprocesses=True,synthetic_source_not_historical_exposure=True))
for path in io.R.glob('tools/*E827*.py'):ast.parse(path.read_text(encoding='utf8'))
io.write(io.BASE+'/qualification_v3.json',dict(utc=io.now(),status='PASS',case_count=len(cases),cases=cases,real_process_cases=processes,actual_subprocess_stages=stages,no_historical_source_parse_or_view=True,image_decode_traps_exercised=True));print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages),real_process_cases=len(processes))))
