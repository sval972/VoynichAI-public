from pathlib import Path
import sys,copy,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1056_io as io
io.packages()
from tools.E1056_directory_A import inspect as A
from tools.E1056_directory_B_v2 import inspect as B
from tools.E1056_owned_PDFs_v2 import make,pdf
from tools.E1056_driver import run
from tools.E1056_lifecycle import render,exact_return
root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);cases=[]
def direct(name,raw,want):
 path=root+'/'+name+'.pdf';io.local(path).open('xb').write(raw);out=[]
 for fn in [A,B]:
  try:out.append(fn(io.local(path),s)['common'])
  except Exception:out.append(None)
 assert out[0]==out[1],name
 if want is None:assert out==[None,None],name
 else:assert out[0]is not None and [r['key']for r in out[0]['entries']]==want and out[0]['named_entry_count']==len(want)and out[0]['zero_named_entries']==(not want),name
 cases.append(name);return path
good=direct('absent',make(),[]);direct('empty',make([]),[])
for n in [1,2,10,256]:
 keys=[('K'+str(j).zfill(3)).encode()for j in range(n)];direct('count_'+str(n),make([b'('+k+b')'for k in keys]),[k.decode()for k in keys])
direct('over_entry_cap',make([('('+str(j)+')').encode()for j in range(257)]),None)
for c in range(32,127):direct('ASCII_'+str(c),make([('<'+format(c,'02X')+'>').encode()]),[chr(c)])
direct('order',make([b'(Z)',b'(A)',b'(M)']),['Z','A','M']);direct('nested',make([b'(A)',b'(B)'],'nested'),['A','B']);direct('escaped',make([b'(A\\(B\\)\\\\C)']),['A(B)\\C']);direct('UTF16ASCII',make([b'<FEFF004100420043>']),['ABC']);direct('max_key',make([b'('+b'x'*240+b')']),['x'*240]);direct('over_key',make([b'('+b'x'*241+b')']),None)
for name,raw in [('nonASCII',make([b'<FEFF03B1>'])),('control',make([b'(A\\nB)'])),('NUL',make([b'<00>'])),('duplicate',make([b'(A)',b'(A)'])),('odd',make([],'odd')),('ambiguous',make([],'ambiguous')),('badnode',make([],'badnode')),('cycle',make([],'cycle')),('depth',make([],'depth'))]:direct(name,raw,None)
# More than1024tree nodes, no giant source: root plus1024empty leaves.
objects={1:b'<< /Type /Catalog /Pages 2 0 R /Names << /EmbeddedFiles 5 0 R >> >>',2:b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',3:b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 10 10] >>',5:b'<< /Kids ['+b' '.join(str(i).encode()+b' 0 R'for i in range(10,1034))+b'] >>'}
objects.update({i:b'<< /Names [] >>'for i in range(10,1034)});direct('node_cap',pdf(objects),None)
import pymupdf
path=root+'/object_streams.pdf'
with pymupdf.open(io.local(root+'/count_2.pdf'))as doc:doc.save(io.local(path),use_objstms=1,deflate=True)
raw=io.local(path).read_bytes();direct('object_streams_recheck',raw,['K000','K001'])
from pypdf import PdfWriter
w=PdfWriter();w.add_blank_page(width=10,height=10);w.encrypt('OWNED');path=root+'/encrypted.pdf'
with io.local(path).open('xb')as f:w.write(f)
direct('encrypted_recheck',io.local(path).read_bytes(),None)
raw=make();start=raw.index(b'startxref\n');raw=raw[:start]+b'startxref\n0\n%%EOF\n';direct('repair_refusal',raw,None)
# Complete independent process flows and both-position provenance faults.
def bind(name,raw=None):
 folder=root+'/'+name;io.local(folder).mkdir(exist_ok=False);p=folder+'/source.pdf';io.local(p).open('xb').write(make()if raw is None else raw);spec=copy.deepcopy(s);spec.update(source=p,source_bytes=io.local(p).stat().st_size,source_SHA256=io.sha(p));return folder,spec
def flow(name,raw=None,faults=None):
 folder,spec=bind(name,raw);config=folder+'/config.json';io.write(config,dict(problem=spec,**({}if faults is None else dict(faults=faults))));a=run(config,folder+'/run',True);io.write(folder+'/final.json',a);assert a['all_owned_children_ended'];return a
good=flow('driver_absent');assert good['P0']=='PASS_SCOPED_PROVENANCE'and good['prediction_pass']is True
positive=flow('driver_positive',make([b'(A)']));assert positive['P0']=='PASS_SCOPED_PROVENANCE'and positive['prediction_pass']is False
refused=flow('driver_refusal',make([b'<FEFF03B1>']));assert refused['P0']=='PASS_SCOPED_PROVENANCE'and refused['prediction_pass']is None and refused['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
  a=flow(role+'_'+fault,faults={role:fault});assert a['P0']!='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None
 a=flow(role+'_valid_disagreement',faults={role:'disagreement'});assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['complete_common_ledgers_identical']is False
for a in [good,positive,refused]:
 raw=render(a);assert len(raw)<=2048 and exact_return(dict(exit_code=0,output=raw.decode()),raw)
 for r in [dict(exit_code=True,output=raw.decode()),dict(exit_code=1,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' ')]:
  try:exact_return(r,raw)
  except AssertionError:pass
  else:raise AssertionError('inexact return accepted')
for p in io.local(root).rglob('*_ledger.json'):assert b'OWNED_CANARY'not in p.read_bytes()
modules={}
for m in list(sys.modules.values()):
 p=getattr(m,'__file__',None)
 if p and Path(p).is_file()and Path(p).suffix in ['.py','.pyc','.pyd','.dll']:modules[Path(p).as_posix()]=hashlib.sha256(Path(p).read_bytes()).hexdigest()
io.write('data/metadata/E1056_selected_engine_runtime.json',dict(utc=io.now(),module_files=[dict(path=p,sha256=h)for p,h in sorted(modules.items())],selected_not_full_OS_or_native_loader_attestation=True))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1056*')if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(root).rglob('*')if p.is_file()]+[io.REG,io.SPEC,'data/metadata/E1056_selected_engine_runtime.json','data/metadata/E1056_owned_engine_probe.json','data/metadata/E1056_owned_engine_probe_v2.json','data/metadata/E1056_prequalification_instrument_revision.json','experiments/E1056_COMPLETION_STATUS_CONTRACT.md','experiments/E1056_PREQUALIFICATION_METADATA_API_ADDENDUM.md']
io.write('data/metadata/E1056_qualification.json',dict(utc=io.now(),status='PASS',direct_owned_cases=cases,full_process_cases=19,bindings={p:io.sha(p)for p in sorted(set(paths))},actual_source_parses=0,source_page_or_attachment_views=0,independent_engine_complete_tree_v2=True,original_incomplete_high_level_API_preserved=True));print('E1056 complete owned two-engine catalog/refusal/process/aggregate qualification PASS; source not parsed.')
