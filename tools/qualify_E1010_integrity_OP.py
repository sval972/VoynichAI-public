from pathlib import Path
import sys,copy,zipfile,io as buffer,struct,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E1010_owned_inputs import bind
from tools.E1010_owned_PNG import make
from tools.E1010_integrity_A import project as A
from tools.E1010_integrity_B import project as B
from tools.E1007_zip_A import inspect_zip as ZA
from tools.E1007_zip_B import inspect_zip as ZB
root=io.BASE+'/qualification/integrity';io.local(root).mkdir(parents=True,exist_ok=False);good=[];bad=[]
def check(name,expected=True,secondary=True,**kwargs):
 p=bind(root+'/'+name+'_input',**kwargs);a,ar,af,ad=A(p,root+'/'+name+'_A',True);b,br,bf,bd=B(p,root+'/'+name+'_B',True);assert a==b and ar==br and ad==bd and a['prediction_pass']is expected and a['secondary_format_prediction_pass']is secondary,name;assert len(ar)==len(af)==len(bf)==16
 for left,right in zip(af,bf):assert io.local(left['path']).read_bytes()==io.local(right['path']).read_bytes()
 good.append(name);return p,a
check('deflate');check('stored',method=0)
badpng=make()[:-1]+bytes([make()[-1]^1]);check('PNG_invalid_complete_bytes',PNG=[badpng]+[make()for _ in range(7)],secondary=False)
check('document_overcap_no_prefix',documents=[b'X'*3073]+[b'Owned\n'for _ in range(7)],secondary=None)
check('document_nonASCII_closed',documents=[b'\xff']+[b'Owned\n'for _ in range(7)],secondary=None)
def refuse(name,edit=None,**kwargs):
 p=bind(root+'/'+name+'_input',**kwargs)
 if edit:edit(p)
 for role,f in [('A',A),('B',B)]:
  out=root+'/'+name+'_'+role
  try:f(p,out,True)
  except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,OSError,EOFError,zipfile.BadZipFile,zlib.error):pass
  else:raise AssertionError((name,role))
  assert not io.local(out).exists(),name
 bad.append(name)
refuse('source_hash',lambda p:p['archives'][0].update(SHA256='0'*64));refuse('directory_hash',lambda p:p['archives'][0].update(expected_derived_metadata_SHA256='0'*64));refuse('member_overcap',documents=[b'X'*65537]+[b'Owned\n'for _ in range(7)])
keys=[['Latin','character%02d'%g,'sample%02d'%s]for g in range(4)for s in range(2)];keys[0][2]='samp*le';refuse('wildcard_before_any_member_open',keys=keys)
paths=['tools/E1010_problem.py','tools/E1010_integrity_A.py','tools/E1010_integrity_B.py','tools/E1010_owned_inputs.py','tools/E1010_selection_A.py','tools/E1010_selection_B.py','tools/E1010_local_A.py','tools/E1010_local_B.py','tools/E1010_PNG_A.py','tools/E1010_PNG_B.py','tools/E1010_document_A.py','tools/E1010_document_B.py','tools/E1010_native.py','tools/E1010_crc_B.py','tools/qualify_E1010_integrity_OP.py'];io.write(io.BASE+'/integrity_qualification.json',dict(utc=io.now(),status='PASS',complete_cases=good,pre_payload_refusals=bad,complete_files_and_manifests_byte_identical=True,actual_selected_names_or_member_opens=0,bindings={p:io.sha(p)for p in paths}));print('E1010 full independent byte/manifest/PNG/document flows PASS',len(good),len(bad))
