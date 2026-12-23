from pathlib import Path
import sys,copy,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E1010_reading import build,exact_return
from tools.E1010_report import render
from tools.E1010_document_A import inspect
root=io.BASE+'/qualification/reading_gates_report';io.local(root).mkdir(parents=True,exist_ok=False);a=io.read(io.BASE+'/qualification/process/positive_audit.json');doc=io.read(io.read(a['actors'][0]['result'])['document_file']['path']);raw,contains=build(a,doc,0);assert contains is False and len(raw)<=3072 and b'Owned full document'not in raw
raw,contains=build(a,doc,1);assert contains is True and raw==b'Owned full document\n';assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw)
for bad in [dict(exit_code=0,output=raw[:-1].decode('ascii')),dict(exit_code=0,output=raw.decode('ascii')+'x'),dict(exit_code=True,output=raw.decode('ascii')),dict(exit_code=1,output=raw.decode('ascii'))]:
 try:exact_return(bad,raw)
 except(ValueError,TypeError,UnicodeError):pass
 else:raise AssertionError('Original return mismatch must refuse')
b=copy.deepcopy(a);b['full_document_admitted_for_single_reading']=False
try:build(b,doc,1)
except ValueError:pass
else:raise AssertionError('Byte/document agreement gate')
for name in ['document_ineligible','contract']:
 b=io.read(io.BASE+'/qualification/process/'+name+'_audit.json');d=None if b['projection']is None else io.read(io.read(b['actors'][0]['result'])['document_file']['path']);r,c=build(b,d,1);assert c is False and b'NO_ELIGIBLE_FULL_DOCUMENT'in r
b=copy.deepcopy(a);d=inspect(b'X'*3072);b['projection']['full_document_status']={k:v for k,v in d.items()if k!='ASCII_document'};r,c=build(b,d,1);assert c is True and len(r)==3072
for value in [a,io.read(io.BASE+'/qualification/process/contract_audit.json')]:assert all(x in render(value)for x in ['**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'])
for p in [io.FREEZE,io.BASE+'/actual_config.json',io.BASE+'/launch_permit.json',io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading']:assert not io.local(p).exists()
probes=[]
for name,command in [('actual_driver',[sys.executable,'-B','-X','utf8',str(R/'tools/E1010_driver.py')]),('aggregate_reading',[sys.executable,'-B','-X','utf8',str(R/'tools/prepare_E1010_reading0.py')]),('document_reading',[sys.executable,'-B','-X','utf8',str(R/'tools/prepare_E1010_reading1.py')])]:
 with io.local(root+'/'+name+'.stdout').open('xb')as stdout,io.local(root+'/'+name+'.stderr').open('xb')as stderr:
  child=subprocess.Popen(command,cwd=R,stdout=stdout,stderr=stderr);rc=child.wait(timeout=10)
 assert rc!=0;probes.append(dict(name=name,returncode=rc,child_ended=True))
 for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
paths=['tools/E1010_reading.py','tools/E1010_view.py','tools/E1010_report.py','tools/prepare_E1010_reading0.py','tools/prepare_E1010_reading1.py','tools/record_E1010_reading0.py','tools/record_E1010_reading1.py','tools/qualify_E1010_reading_gates_report_OP.py'];io.write(io.BASE+'/reading_gates_report_qualification.json',dict(utc=io.now(),status='PASS',probes=probes,aggregate_no_source_document=True,full_document_no_prefix_exactcap=True,original_return_mismatch_refused=True,source_document_admission_requires_full_agreement=True,five_plain_language_parts=True,no_actual_selected_name_or_member_decoding=True,bindings={p:io.sha(p)for p in paths}));print('E1010 two whole original views/order gates/exact-return/source-admission/report checks PASS.')
