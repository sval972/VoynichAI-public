from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E908_io as io,E908_contract as p,E908_reference as q,E908_reader as reader
from tools.run_E908 import pipeline
from tools.E908_verify import check
OUT=io.BASE+'/qualification/v2';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]

def xml_same(label,b,valid=True):
 values=[]
 for f in [p.xml_metadata,q.xml_metadata]:
  try:values.append(f(b))
  except Exception as e:
   # Qualification records parser refusal; unexpected exception classes fail below.
   assert type(e).__name__ in ['ValueError','UnicodeDecodeError','ParseError','ExpatError'],type(e).__name__;values.append(None)
 assert (values[0]is not None)==(values[1]is not None)==valid,label
 if valid:assert values[0]==values[1],label
 cases.append(label);return values[0]

def xml(n=1,typ='Normal'):return ('<book><pageData>'+''.join('<page leafNum="'+str(i)+'"><pageType>'+typ+'</pageType><pageNumber>'+str(i+1)+'</pageNumber></page>' for i in range(n))+'</pageData></book>').encode()
for n in [1,20,21,22,1096,2048]:assert xml_same('XML-count-'+str(n),xml(n))['page_records']==n
for n in [0,2049]:xml_same('XML-count-refusal-'+str(n),xml(n),False)
for label,b in [('UTF8',xml(1,'العربية 🙂')),('EOL',b'<book><pageData><page leafNum="0"><pageType>A\r\nB&amp;C</pageType><pageNumber/></page></pageData></book>'),('CDATA',b'<book><pageData><page><pageType>A<![CDATA[B]]>C</pageType></page></pageData></book>'),('duplicates-empty-nested',b'<book><pageData><page leafNum=" 01"><pageType/><pageType>Title</pageType><pageNumber><x/></pageNumber></page><page leafNum="1"/><page leafNum="1"/></pageData></book>'),('comment',b'<book><pageData><page><pageType>A<!--comment-->B</pageType></page></pageData></book>')]:xml_same(label,b)
a=xml_same('normalization',b'<book><pageData><page leafNum="&#48;"><pageType>A\r\nB&amp;C</pageType></page></pageData></book>');assert a['rows'][0]['leafNum_attribute']=='0' and a['rows'][0]['pageType_occurrences'][0]['value']=='A\nB&C'
for leaf in ['', '01',' 1','+1','١','1234567']:
 a=xml_same('leaf-literal-'+repr(leaf),('<book><pageData><page leafNum="'+leaf+'"/></pageData></book>').encode());assert a['rows'][0]['leafNum_attribute']==leaf and a['rows'][0]['leafNum_integer']==(1 if leaf=='01' else None)
for label,b in [('DTD',b'<!DOCTYPE book><book><pageData><page/></pageData></book>'),('ENTITY',b'<!DOCTYPE book [<!ENTITY x "X">]><book><pageData><page/></pageData></book>'),('namespace',b'<book xmlns="urn:x"><pageData><page/></pageData></book>'),('root',b'<wrong/>'),('two-pageData',b'<book><pageData/><pageData/></book>'),('encoding',b'<?xml version="1.0" encoding="ISO-8859-1"?><book><pageData><page/></pageData></book>'),('badUTF8',b'\xff'),('incomplete',b'<book>'),('cap',b'x'*1048577),('text-cap',xml(1,'x'*257)),('depth',b'<book>'+b'<x>'*65+b'</x>'*65+b'<pageData><page/></pageData></book>')]:xml_same(label,b,False)
assert xml_same('title-overflow',xml(17,'Title'))['metadata_Title_like_XML_indices']=='UNKNOWN_TITLE_LIST_LIMIT'
assert xml_same('no-title-normalization',xml(1,' title '))['metadata_Title_like_XML_indices']==[]
base=dict(page_count=1,pages=[dict(PDF_page=1,rotation=0,UserUnit=1,MediaBox=[0,0,100,200],CropBox=[0,0,100,200])])
for delta,expected in [(0,True),(.005,True),(.0051,True),(.00511,False),(-.00511,False)]:
 b=copy.deepcopy(base);b['pages'][0]['MediaBox'][2]+=delta;assert p.agree(base,b)==q.agree(base,b)==expected;cases.append('box-tolerance-'+str(delta))
b=copy.deepcopy(base);b['pages'][0]['rotation']=360;assert p.agree(base,b) and q.agree(base,b);cases.append('rotation-mod360')
for key,value in [('rotation',45),('rotation',True),('UserUnit',2),('PDF_page',2),('MediaBox',[0,0,0,200]),('CropBox',[0,0,float('nan'),200]),('MediaBox',[0,0,10001,200])]:
 b=copy.deepcopy(base);b['pages'][0][key]=value;assert not p.agree(base,b) and not q.agree(base,b);cases.append('geometry-refusal-'+key+repr(value))
for text in ['Pages: 0\nEncrypted: no\n','Pages: 2049\nEncrypted: no\n','Pages: 1\nPages: 1\nEncrypted: no\n','Pages: 1\nEncrypted: yes\n','Pages: 1\n']:
 try:q.probe(text)
 except ValueError:cases.append('probe-refusal-'+str(len(cases)))
 else:raise AssertionError('probe')
src=OUT+'/synthetic.xml';io.local(src).write_bytes(xml(20));actual=[]
for n,pdf in zip([20,21,22],io.FIXTURES):
 xs=OUT+'/synthetic_'+str(n)+'.xml';io.local(xs).write_bytes(xml(n));out=OUT+'/actual_'+str(n);assert pipeline(out,pdf,xs);a=check(out,pdf,xs);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='PDF_XML_METADATA_ONLY' and a['PDF']['page_count']==n;actual.append(out);cases.append('actual-Poppler-pypdf-XML-'+str(n))
assert len(reader.text(a))<16384
# Preserve originals before deliberate corruption of a source-free result.
path=actual[-1]+'/pypdf.json';v=io.read(path);io.local(path).rename(io.local(actual[-1]+'/original_pypdf.json'));v['value']['pages'][0]['MediaBox'][2]+=1;io.write(path,v);assert check(actual[-1],io.FIXTURES[-1],OUT+'/synthetic_22.xml')['P1']=='PARTIAL_OR_UNSUPPORTED_METADATA';cases.append('corrupt-box-no-admission')
badpdf=OUT+'/bad.pdf';io.local(badpdf).write_bytes(b'NOT A PDF');badxml=OUT+'/bad.xml';io.local(badxml).write_bytes(b'<book>')
assert pipeline(OUT+'/source_refusal',badpdf,badxml);a=check(OUT+'/source_refusal',badpdf,badxml);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='PARTIAL_OR_UNSUPPORTED_METADATA';cases.append('actual-source-refusal-not-technical-success')
# Driver injection executes real failed/timed processes; no fabricated successful child receipts.
stages=[]
for label in ['failed_worker','timeout','missing_result','deadline']:
 def owner(cmd,stem,timeout):
  if label=='timeout':return io.owned([io.WORKER,'-X','utf8','-c','import time;time.sleep(5)'],stem,.1)
  if 'tools/E908_metadata_worker.py'in cmd:
   return io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)' if label=='failed_worker' else 'print(1)'],stem,timeout)
  return io.owned(cmd,stem,timeout)
 out=OUT+'/stage_'+label
 if label=='deadline':
  ticks=iter([0,181,182]);assert not pipeline(out,io.FIXTURES[0],src,clock=lambda:next(ticks));assert check(out,io.FIXTURES[0],src)['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE'
 else:
  assert not pipeline(out,io.FIXTURES[0],src,owner=owner);s=io.read(out+'/summary.json');assert s['technical_partial'] and s['all_owned_children_ended']
  try:check(out,io.FIXTURES[0],src)
  except AssertionError:cases.append('independent-command-mismatch-rejected-'+label)
  else:raise AssertionError('injected command must not masquerade as required stage')
 stages.append(label)
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',s);assert s['child_ended'] and s['timeout']==(label=='timeout') and (s['returncode']==0)==(label=='success');controls.append(label)
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 b=OUT+'/nested/reading_'+label;io.local(b).mkdir(parents=True);io.write(b+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=b+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:io.local(path).write_bytes(json.dumps(dict(status=label,note='Synthetic العربية 🙂 strict bytes.'),ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E908_reading.py',b,path],b+'/child',10);io.write(b+'/terminal.json',s);assert s['child_ended'] and (s['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(label)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_Poppler_pypdf_XML_fixtures=3,actual_source_refusal=1,actual_box_corruption_refused=True,driver_failure_cases=stages,real_owned_process_controls=controls,actual_reader_cases=readers,real_network_requests=0,actual_source_PDF_XML_parses=0));print(json.dumps(dict(status='PASS',checks=len(cases),fixtures=3)))
