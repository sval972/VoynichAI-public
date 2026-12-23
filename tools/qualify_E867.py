from pathlib import Path
import sys,json,copy,time,zipfile,zlib,struct,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E867_io as io,E867_contract as p,E867_reference as q
from tools.E867_fixtures import defaults,make
from tools.run_E867 import pipeline
from tools.E867_verify import check
from tools.E867_reader import text
OUT=io.BASE+'/qualification/metadata';io.local(OUT).mkdir();cases=[];profiles=[]
for old in io.read(io.REG)['profiles']:
 v=copy.deepcopy(old);v['source_requires_dist']=['SYNTHETIC>=1.0','OPTIONAL; extra == "training"'];v['source_requires_python']='>=3.8';profiles.append(v)
exceptions=(ValueError,UnicodeError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError)

def same(label,profile=None,files=None,parsed=True,identity=True):
 profile=profiles[0] if profile is None else profile;raw=make(profile,files);values=[];path=OUT+'/'+str(len(cases)).zfill(3)+'_'+label+'.whl';io.local(path).open('xb').write(raw)
 for fn in [p.inspect,q.inspect]:
  try:value=fn(raw,profile)
  except exceptions:value=None
  values.append(value)
 assert (values[0]is not None)==(values[1]is not None)==parsed,label
 if parsed:assert values[0]==values[1] and values[0]['metadata']['identity_all']==identity,label
 cases.append(label);return values[0]

for v in profiles:same('six_fixed_identity_'+str(v['index']),v)
d=profiles[0]['distribution_directory'];base=defaults(profiles[0])
for label,kind,old,new in [('wrong_name','METADATA',b'Name: timm',b'Name: different'),('wrong_version','METADATA',b'Version: 0.9.16',b'Version: 9.9.9'),('duplicate_name','METADATA',b'Name: timm',b'Name: timm\nName: timm'),('duplicate_version','METADATA',b'Version: 0.9.16',b'Version: 0.9.16\nVersion: 0.9.16'),('wrong_tag','WHEEL',b'Tag: py3-none-any',b'Tag: cp312-cp312-win_amd64'),('duplicate_tag','WHEEL',b'Tag: py3-none-any',b'Tag: py3-none-any\nTag: py3-none-any'),('overlap_tags','WHEEL',b'Tag: py3-none-any',b'Tag: py3.py3-none-any'),('wrong_wheel_version','WHEEL',b'Wheel-Version: 1.0',b'Wheel-Version: 2.0'),('wrong_root_boolean','WHEEL',b'Root-Is-Purelib: false',b'Root-Is-Purelib: UNKNOWN')]:
 files=base.copy();files[d+'/'+kind]=files[d+'/'+kind].replace(old,new);same(label,files=files,identity=False)
for label,old,new in [('root_true',b'Root-Is-Purelib: false',b'Root-Is-Purelib: true'),('uppercase_tags',b'Tag: py3-none-any',b'Tag: PY3-NONE-ANY')]:
 files=base.copy();files[d+'/WHEEL']=files[d+'/WHEEL'].replace(old,new);same(label,files=files)
for kind in ['METADATA','WHEEL']:
 files=base.copy();files.pop(d+'/'+kind);same('missing_'+kind,files=files,parsed=False)
for label,raw in [('bad_utf8',b'\xff'),('surrogate_utf8',b'\xed\xa0\x80'),('metadata_cap',b'X'*65537)]:
 files=base.copy();files[d+'/METADATA']=raw;same(label,files=files,parsed=False)
files=base.copy();files[d+'/WHEEL']=b'Wheel-Version: 1.0\nRoot-Is-Purelib: false\nTag: py3-none-any\nGenerator: '+b'X'*4097+b'\n';same('header_scalar_cap',files=files,parsed=False)
files=base.copy();files[d+'/METADATA']=b'Name: timm\nVersion: 0.9.16\n'+b'Classifier: SYNTHETIC\n'*129;same('header_count_cap',files=files,parsed=False)
files=base.copy();files[d+'/METADATA']=files[d+'/METADATA'].replace(b'Requires-Dist: SYNTHETIC>=1.0',b'Requires-Dist: SYNTHETIC>=2.0');a=same('literal_requires_difference',files=files);assert a['metadata']['comparisons']['requires_dist_literal_equal']is False
v=copy.deepcopy(profiles[0]);v['source_requires_dist']=None;v['source_requires_python']=None;a=same('source_null_embedded_absent',v);assert a['metadata']['comparisons']['requires_dist_literal_equal']is None and a['metadata']['comparisons']['requires_dist_relation']=='SOURCE_NULL_EMBEDDED_ABSENT' and a['metadata']['headers']['METADATA']['header_presence']['Requires-Dist']is False
files=defaults(v);files[d+'/METADATA']=files[d+'/METADATA'].replace(b'License: SYNTHETIC CLAIM',b'Requires-Dist: NEW_SYNTHETIC\nLicense: SYNTHETIC CLAIM');a=same('source_null_embedded_present',v,files);assert a['metadata']['comparisons']['requires_dist_relation']=='SOURCE_NULL_EMBEDDED_PRESENT'
v=copy.deepcopy(profiles[0]);v['source_requires_dist']=[];v['source_requires_python']='';a=same('empty_list_and_empty_python_header',v);assert a['metadata']['comparisons']['requires_dist_literal_equal'] and a['metadata']['headers']['METADATA']['header_presence']['Requires-Python']
files=base.copy();files[d+'/LICENSE']=b'\xff';files[d+'/NOTICE.txt']=b'SYNTHETIC_UNREAD';files['synthetic.pth']=b'SYNTHETIC_NOT_EXECUTED';files[d+'/entry_points.txt']=b'SYNTHETIC_NOT_EXECUTED';files['synthetic.data/scripts/a']=b'SYNTHETIC_NOT_EXECUTED';a=same('locators_without_license_code_body_review',files=files);assert len(a['metadata']['license_body_locators'])==2 and len(a['unreviewed_entrypoint_hook_locators'])==3
for v in profiles:
 raw=make(v);path=OUT+'/driver_fixture_'+str(v['index'])+'.whl';io.local(path).open('xb').write(raw);v.update(source_path=path,expected_size=len(raw),expected_SHA256=hashlib.sha256(raw).hexdigest())
source=OUT+'/profiles.json';io.write(source,dict(profiles=profiles));stages=[]
for mode in ['good','failed_worker','missing_result','timeout','deadline','corrupt_result']:
 out=OUT+'/stage_'+mode
 def owner(cmd,stem,timeout):
  if mode=='failed_worker':io.write(cmd[-1],dict(SYNTHETIC_collision=True))
  s=io.owned(cmd,stem,.000001 if mode=='timeout' else timeout)
  if mode=='missing_result' and s['returncode']==0:io.local(cmd[-1]).rename(io.local(cmd[-1]+'.preserved'))
  return s
 ticks=iter([0,121,122]) if mode=='deadline' else None;complete=pipeline(out,source,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='corrupt_result':
  path=out+'/reference.json';v=io.read(path);io.local(path).rename(io.local(out+'/original_reference.json'));v['records'][0]['value']['member_count']+=1;io.write(path,v)
  try:check(out,source)
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  a=check(out,source);assert (a['P0']=='PASS_SCOPED_PROVENANCE')==complete==(mode=='good') and (a['P1']=='SIX_ARCHIVE_RECORD_INTEGRITIES')==(mode=='good');stages.append(dict(mode=mode,complete=complete))
  if mode=='good':assert a['prediction_all_identities'] and a['prediction_nonnull_requires_dist_literal_match'] and text(a).isascii()
good=check(OUT+'/stage_good',source);bad=copy.deepcopy(good);bad['projection'][0]['metadata']['SYNTHETIC_CAP']='X'*48000
try:text(bad)
except ValueError:cases.append('summary_cap_refused')
else:raise AssertionError('summary cap')
old=io.read('results/E865/v1/qualification.json');batch=io.read('results/E865/v1/qualification_batch.json');assert old['status']==batch['status']=='PASS' and len(old['actual_reader_cases'])==5 and len(old['real_owned_process_controls'])==3 and len(batch['release_gate_cases'])==10
io.write(io.BASE+'/qualification_metadata.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_staged_driver_cases=stages,reused_E865_reader5_controls3_gate10_not_fresh=True,reused_qualification_bindings={x:io.sha(x) for x in ['results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json']},no_actual_source_wheel_ZIPparse=True,no_request_target_import_or_model_native=True));print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages))))
