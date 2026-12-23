from pathlib import Path
import sys,itertools,copy,ast,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1047_io as io,E1047_prose_A as A,E1047_prose_B as B
from tools.E1047_owned import bind,PROSE
from tools.E1047_driver import run
from tools.E1047_assessment_A import assess as SA,NAMES
from tools.E1047_assessment_B import assess as SB
from tools.E1047_lifecycle import runtime,render,exact_return
from tools.E1047_source_view import exact_return as source_return
def refuses(call):
 try:call()
 except (AssertionError,ValueError,TypeError,KeyError,UnicodeError):return True
 raise RuntimeError('owned invalid control accepted')
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);p=io.read(io.SPEC);checks=[];digest=hashlib.sha256();count=0
 scalars=list(range(256))+[511,2047,2048,55295,57344,65535,65536,1114111,0x2028,0xfeff]
 for n in scalars:
  text=chr(n);raw=text.encode('utf8');assert B.decode(raw)==text and A.quote(text)==B.quote(text)and json.loads(B.quote(text))==text;assert A.project(raw,p)==B.project(raw,p);digest.update(A.quote(text));count+=1
 for n in range(256):
  raw=bytes([n]);
  try:left=raw.decode('utf8');valid=True
  except UnicodeError:valid=False
  if valid:assert B.decode(raw)==left
  else:assert refuses(lambda:B.decode(raw))
  assert A.project(raw,p)==B.project(raw,p)
 checks.append('Unicode_boundaries_all_single_bytes_manual_UTF8_and_exact_JSON_escapes')
 invalid=[b'\xc0\x80',b'\xe0\x80\x80',b'\xed\xa0\x80',b'\xf4\x90\x80\x80',b'\xf5\x80\x80\x80',b'\xe2\x82',b'\x80',b'\xf0\x28\x8c\xbc']
 for raw in invalid:assert A.project(raw,p)==B.project(raw,p)and A.project(raw,p)['status']=='UNSUPPORTED_UTF8'
 for n in [0,1,8,11,31,127,128,159]:assert A.project(chr(n).encode(),p)==B.project(chr(n).encode(),p)and A.project(chr(n).encode(),p)['status']=='UNSUPPORTED_CONTROL'
 for n in [9,10,12,13]:assert A.project(chr(n).encode(),p)==B.project(chr(n).encode(),p)and A.project(chr(n).encode(),p)['status']=='COMPLETE'
 checks.append('overlong_surrogate_range_truncated_continuation_and_fixed_control_policy')
 headers=0
 for lead,sep,role,site,writer,rep,ending in itertools.product([b'',b'\t',b'  '],[b' ',b'\t',b' \t'],[b'trn',b'tst'],[b'UJI',b'UPV'],[b'00',b'01',b'60',b'99'],[b'01',b'02'],[b'',b'\n',b'\r\n']):
  raw=lead+b'WORD'+sep+'é'.encode()+sep+role+b'_'+site+b'_W'+writer+b'-'+rep+ending;assert A.example(raw)is True and B.example(raw)is True and A.project(raw,p)==B.project(raw,p)and A.project(raw,p)['status']=='REFUSED_RECORD_EXAMPLE';headers+=1
 for raw in [b'POINTS 1 # 0 0\n',b' \tPOINTS\t0002\t#\r\n',b'\xff\nWORD A tst_UJI_W01-01\n',b'\xff\nPOINTS 2 # 1 2 3 4\n']:assert A.project(raw,p)==B.project(raw,p)and A.project(raw,p)['status']=='REFUSED_RECORD_EXAMPLE'
 for raw in [b'WORD <character> <session>\n',b'POINTS <count> # <positions>\n',b'WORD A trn_UJI_W01-03\n',b'POINTS 2 #X\n']:assert A.example(raw)is False and B.example(raw)is False
 checks.append('exhaustive_declared_header_endings_whitespace_and_example_guard_before_UTF8')
 edge=('\u07ff'*5460+'x'*5).encode();assert len(A.quote(edge.decode()))==32768
 for raw,status in [(b'x'*16384,'COMPLETE'),(b'x'*16385,'CENSORED_RAW'),(edge,'COMPLETE'),(edge+b'x','CENSORED_QUOTED_VIEW')]:assert A.project(raw,p)==B.project(raw,p)and A.project(raw,p)['status']==status
 for raw in [PROSE,'é𐐀\r\n"\\\t'.encode(),edge]:
  view=A.quote(raw.decode());assert source_return(dict(exit_code=0,output=view.decode()),view)
  for bad in [dict(exit_code=True,output=view.decode()),dict(exit_code=0,output=view.decode()[:-1]),dict(exit_code=0,output=view.decode()+' '),{}]:assert refuses(lambda:source_return(bad,view))
 checks.append('exact_source_and_quoted_caps_and_original_quoted_return_no_plaintext_fallback')
 projection=A.project(PROSE,p)
 for mask in range(8):
  flags={name:bool(mask>>i&1)for i,name in enumerate(NAMES)};assessment=dict(documentary_window_available=True,availability_reason='OWNED formal support only, not real semantics.',support=flags,evidence={n:dict(start=0,end=5,paraphrase='Owned formal anchor')if flags[n]else None for n in NAMES});left=SA(projection,assessment);assert left==SB(projection,assessment)and left['prediction_pass']is(mask==7)
 unavailable=dict(documentary_window_available=False,availability_reason='OWNED unavailable',support={n:None for n in NAMES},evidence={n:None for n in NAMES});assert SA(None,unavailable)==SB(None,unavailable)and SA(None,unavailable)['prediction_pass']is None
 invalid=copy.deepcopy(unavailable);invalid['support'][NAMES[0]]=False
 for fn in [SA,SB]:assert refuses(lambda:fn(None,invalid))
 long=A.project(('owned '*30).encode(),p);assessment=dict(documentary_window_available=True,availability_reason='OWNED excessive quotes',support={n:True for n in NAMES},evidence={n:dict(start=0,end=len(long['source_text']),paraphrase='Owned')for n in NAMES})
 for fn in [SA,SB]:assert refuses(lambda:fn(long,assessment))
 assessment=dict(documentary_window_available=True,availability_reason='OWNED strict span',support={n:True for n in NAMES},evidence={n:dict(start=True,end=5,paraphrase='Owned')for n in NAMES})
 for fn in [SA,SB]:assert refuses(lambda:fn(projection,assessment))
 checks.append('all8_support_conjunctions_unavailable_None_quotes_and_strict_spans')
 io.write(io.BASE+'/source_free_controls.json',dict(utc=io.now(),status='PASS',Unicode_scalar_cases=count,single_byte_cases=256,header_variants=headers,complete_quote_fingerprint=digest.hexdigest(),actual_companion_guards_or_decodes_or_views=0,control_policy_allowed_scalars=[9,10,12,13],all_other_C0_C1_controls_refused=True,one_semantic_observer_not_independent_human_review=True))
 cases=[('prose',PROSE,'COMPLETE'),('record',b'WORD A tst_UJI_W01-01\n','REFUSED_RECORD_EXAMPLE'),('rawcap',b'x'*16385,'CENSORED_RAW'),('badUTF8',b'\xff','UNSUPPORTED_UTF8'),('control',b'\0','UNSUPPORTED_CONTROL'),('viewcap',edge+b'x','CENSORED_QUOTED_VIEW')]
 for name,raw,status in cases:
  folder=root+'/pipeline_'+name;p=bind(folder+'/input',raw);cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['complete_ledgers_identical']is True and a['projection']['status']==status and a['all_owned_children_ended'];view=render(a);assert exact_return(dict(exit_code=0,output=view.decode()),view)
  for bad in [dict(exit_code=True,output=view.decode()),dict(exit_code=0,output=view.decode()[:-1]),dict(exit_code=0,output=view.decode()+' '),{}]:assert refuses(lambda:exact_return(bad,view))
  checks.append(name+'_complete_pipeline_and_original_aggregate')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
   folder=root+'/'+role+'_'+fault;p=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=p,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']!='PASS_SCOPED_PROVENANCE'and a['projection']is None and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 folder=root+'/different_raw';p=bind(folder+'/input',other=PROSE+b'!');cp=folder+'/config.json';io.write(cp,dict(problem=p));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']!='PASS_SCOPED_PROVENANCE'and a['projection']is None;checks.append('different_source_versions_not_merged')
 p=bind(root+'/strict/input');bad=copy.deepcopy(p);bad['source_cap']=True;assert refuses(lambda:io.validate(bad,True));bad=copy.deepcopy(p);bad['prose_only_refuse_recognized_record_examples']=False;assert refuses(lambda:io.validate(bad,True));checks.append('strict_caps_and_no_source_example_gate_relaxation')
 fixture=io.read(root+'/pipeline_prose/audit.json');huge=copy.deepcopy(fixture);huge['projection']['OWNED_padding']='x'*5000;assert refuses(lambda:render(huge));checks.append('whole_authored_aggregate_cap_no_shortening')
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=3 and len({d['path']for d in r})==len(r)
 for path in (R/'tools').glob('*E1047*.py'):ast.parse(path.read_text())
 paths=[q.relative_to(R).as_posix()for q in(R/'tools').glob('*E1047*.py')]+['tools/E1045_io.py','tools/E1010_process_tree_v2.py',io.BASE+'/source_free_controls.json'];io.write('data/metadata/E1047_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,actual_companion_guards_or_decodes_or_views=0,runtime_files=r,bindings={q:io.sha(q)for q in paths}));print('E1047 owned byte-example/UTF8/quoted whole-frame/strict semantics/process/source/original-return qualification PASS; actual companion unopened as prose.')
if __name__=='__main__':main()
