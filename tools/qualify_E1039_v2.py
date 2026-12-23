from pathlib import Path
import sys,copy,hashlib,gzip,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1039_io as io
from tools import E1039_parser_A as A,E1039_parser_B as B
from tools.E1039_stats_A import Stats as SA
from tools.E1039_stats_B import Stats as SB
from tools.E1039_owned import bind,document
from tools.E1039_writer import Writer,CompressedCap
from tools.E1039_container import rows
from tools.E1039_verify_record import verify
from tools.E1039_driver import run
from tools.E1039_lifecycle import runtime,render,exact_return
def main():
 root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);p=bind(root+'/base/input');checks=[];base=document()
 for name,raw in [('LF',base),('CRLF',document(b'\r\n')),('unterminated',document(final_ending=False)),('count_zeros',document(zero_counts=True)),('tabs_spaces',base.replace(b' ',b'\t  ').replace(b'\n',b' \t\n')),('astral',base.replace('é'.encode(),'𐐀'.encode())),('Unicode_whitespace_label',base.replace(b' A ',b' \xc2\xa0 '))]:
  left=list(A.parse(raw,p));assert left==list(B.parse(raw,p));a=SA();b=SB();cursor=line_index=0
  for i,row in enumerate(left):a.add(row);b.add(row);cursor,line_index=verify(row,raw,p,i,cursor,line_index)
  assert cursor==len(raw)and a.finish(p)==b.finish(p);v=a.finish(p);assert v['primary']is True and v['secondary']is True and (v['records'],v['strokes'],v['points'],v['consecutive_duplicate_points'],v['negative_coordinate_tokens'])==(8,16,32,8,16);checks.append('full_records_spans_stats_'+name)
 numeric_cases=0
 for value in range(-256,257):
  digits=str(abs(value));sign='-'if value<0 else''
  for text in [sign+digits,sign+digits.zfill(4),('+'+digits)if value>=0 else'-'+digits.zfill(8)]:assert A.integer(text.encode())==B.integer(text.encode())==value;numeric_cases+=1
 for text,value in [('-0',0),('+0',0),('0000000000',0),('-2147483648',-2147483648),('+2147483647',2147483647),('2147483647',2147483647)]:assert A.integer(text.encode())==B.integer(text.encode())==value;numeric_cases+=1
 for token in [b'',b'+',b'--1',b'2147483648',b'-2147483649',b'00000000000',b'1.0',b'1e2',b'NaN','١'.encode(),b' 1',b'1\r']:
  for fn in [A.integer,B.integer]:
   try:fn(token);raise RuntimeError('invalid integer accepted')
   except ValueError:pass
 checks.append('independent_signed_integer_'+str(numeric_cases)+'_cases_and_refusals')
 invalid=[base.replace(b'NUMSTROKES 2',b'NUMSTROKES 0',1),base.replace(b'NUMSTROKES 2',b'NUMSTROKES 6',1),base.replace(b'NUMSTROKES 2',b'NUMSTROKES +2',1),base.replace(b'POINTS 3',b'POINTS 100001',1),base.replace(b'POINTS 3',b'POINTS 00000000003',1),base.replace(b'POINTS 3',b'POINTS 2',1),base.replace(b'# -0',b'OTHER -0',1),base.replace(b'trn_UJI',b'tst_UJI',1),base.replace(b'W01-01',b'W61-01',1),base.replace(b'UJI_W01',b'UPV_W01',1),base.replace(b'W01-01',b'W01-03',1),base.replace(b' -1 ',b' 2147483648 ',1),base.replace(b' -1 ',b' 1e2 ',1),base.replace(b'WORD A',b'WORD AA',1),base.replace('é'.encode(),'é'.encode(),1),base.replace(b'WORD A',b'WORD \xff',1),base+b'UNKNOWN\n',base+b'\xff\n',b'\xef\xbb\xbf'+base,base+b'\n',base.replace(b'NUMSTROKES',b'// comment\nNUMSTROKES',1),base.split(b'\n',2)[0]+b'\n']
 for raw in invalid:
  for parser in [A,B]:
   try:list(parser.parse(raw,p));raise RuntimeError('invalid record accepted')
   except ValueError:pass
 checks.append('strict_UTF8_role_grammar_count_arity_directive_refusals_'+str(len(invalid)))
 for raw,override in [(bytearray(base),{}),(base,dict(source_cap=len(base)-1)),(base,dict(line_cap=1)),(base,dict(line_byte_cap=1)),(base,dict(record_cap=1))]:
  for parser in [A,B]:
   try:list(parser.parse(raw,dict(p,**override)));raise RuntimeError('whole byte/type/count cap accepted')
   except ValueError:pass
 checks.append('whole_source_line_record_caps_no_salvage')
 row=next(A.parse(base,p));bad=copy.deepcopy(row);point=bad['strokes'][0]['points'][0];point[6:8]=point[4:6];point[3]=point[2]
 try:verify(bad,base,p,0,0,0);raise RuntimeError('overlapping token source spans accepted')
 except AssertionError:pass
 checks.append('parent_token_coverage_independent_overlap_refusal')
 container=root+'/containers';io.local(container).mkdir();path=container+'/good.gz';writer=Writer(path,p);writer.add(dict(owned='container'));receipt=writer.receipt();assert list(rows(path,receipt,p))==[dict(owned='container')]
 binary=io.local(path).read_bytes()
 for name,data in [('truncated',binary[:-1]),('trailing',binary+b'X'),('concatenated',binary+gzip.compress(b'',mtime=0))]:
  qpath=container+'/'+name+'.gz';io.local(qpath).open('xb').write(data);r=dict(receipt,compressed_bytes=len(data),compressed_SHA256=io.sha(qpath))
  try:list(rows(qpath,r,p));raise RuntimeError('incomplete/trailing/second gzip admitted')
  except (AssertionError,ValueError,zlib.error):pass
 for key,value in [('rows',True),('decoded_bytes',0),('decoded_SHA256','0'*64),('status','INCOMPLETE_CONTAINER')]:
  try:list(rows(path,dict(receipt,**{key:value}),p,True));raise RuntimeError('bad receipt admitted')
  except (AssertionError,ValueError):pass
 checks.append('strict_gzip_EOF_no_trailing_or_second_member_and_receipts')
 limits=dict(p,ledger_compressed_cap=64);path=container+'/overflow.gz';writer=Writer(path,limits);payload=''.join(hashlib.sha256(i.to_bytes(4,'little')).hexdigest()for i in range(512))
 try:writer.add(dict(owned=payload))
 except CompressedCap:pass
 r=writer.receipt();assert r['status']=='INCOMPLETE_CONTAINER'and r['compressed_bytes']==65
 try:list(rows(path,r,limits,True));raise RuntimeError('incomplete container decoded')
 except AssertionError:pass
 for name,update in [('row',dict(record_logical_cap=16)),('logical',dict(ledger_logical_cap=16)),('count',dict(record_cap=0))]:
  writer=Writer(container+'/'+name+'.gz',dict(p,**update))
  try:writer.add(dict(owned='x'*100));raise RuntimeError('record/logical/count admission cap accepted')
  except ValueError:pass
  r=writer.receipt();assert r['rows']==0 and r['decoded_bytes']==0
 checks.append('hard_compressed_cap_plus_one_and_record_logical_count_caps')
 variants=[('positive',base,True,True),('matrix_nonpass',base.replace(b'W02-02',b'W02-01'),False,True),('no_duplicates',document(no_duplicates=True),True,False),('unsupported',base+b'\xff\n',None,None),('empty',b'',False,False)]
 for name,raw,primary,secondary in variants:
  folder=root+'/pipeline_'+name;problem=bind(folder+'/input',raw);cp=folder+'/config.json';io.write(cp,dict(problem=problem));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is primary and a['secondary_prediction_pass']is secondary and a['all_owned_children_ended'];authored=render(a);assert exact_return(dict(exit_code=0,output=authored.decode()),authored)
  for bad in [dict(exit_code=True,output=authored.decode()),dict(exit_code=0,output=authored.decode()[:-1]),dict(exit_code=0,output=authored.decode()+' '),{}]:
   try:exact_return(bad,authored);raise RuntimeError('bad aggregate original accepted')
   except ValueError:pass
  checks.append(name+'_full_pipeline_and_whole_original')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','receipt_missing','receipt_mutation','receipt_truncation','input_mutation']:
   folder=root+'/'+role+'_'+fault;problem=bind(folder+'/input');cp=folder+'/config.json';io.write(cp,dict(problem=problem,faults={role:fault}));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['prediction_pass']is None and a['secondary_prediction_pass']is None and a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 problem=bind(root+'/strict/input');problem['expected_records']=True
 try:io.validate(problem,True);raise RuntimeError('bool expected count accepted')
 except AssertionError:pass
 checks.append('strict_configuration_integers')
 assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/launch_permit.json').exists();r=runtime();assert len(r)>=2 and len({d['path']for d in r})==len(r);paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1039*.py')]+['tools/E1010_process_tree_v2.py','experiments/E1039_CONTAINER_CAP_CLARIFICATION_v1.md','data/metadata/E1039_container_clarification_registration.json'];io.write('data/metadata/E1039_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,numeric_owned_cases=numeric_cases,actual_TRAIN_decoding=0,runtime_files=r,bindings={p:io.sha(p)for p in paths}));print('E1039 owned exact parsers/lexemes/matrix/duplicates/spans/gzip/caps/full-ledger/process/original-return qualification PASS; actual TRAIN undecoded.')
if __name__=='__main__':main()
