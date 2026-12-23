from pathlib import Path
import sys,copy,json,struct,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP013_io as io
from tools.OP013_packet_A import header as headA,select as selectA
from tools.OP013_reference_B import header as headB,select as selectB,crc
from tools.OP013_driver import run
Q=io.BASE+'/qualification/v1';io.local(Q).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=[]

def check(name,ok):
 assert ok,name
 checks.append(name)

def chunk(kind,data):return len(data).to_bytes(4,'big')+kind+data+zlib.crc32(kind+data).to_bytes(4,'big')
def png(width=16,height=8,depth=8,color=2,compression=0,filtering=0,interlace=0):
 h=struct.pack('>IIBBBBB',width,height,depth,color,compression,filtering,interlace);pixels=b''.join(b'\0'+bytes([40,80,120])*width for _ in range(height));return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',h)+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b'')
raw=png();check('CRC_standard_vector',crc(b'123456789')==0xcbf43926);check('CRC_empty',crc(b'')==zlib.crc32(b''))
for i in range(256):check('CRC_byte_'+str(i),crc(bytes([i]))==zlib.crc32(bytes([i])))
def header_case(name,value,valid=True,pixels=[16,8]):
 results=[]
 for fn in [headA,headB]:
  try:r=fn(value,pixels)
  except Exception:r=None
  results.append(r)
 check(name,results[0]==results[1]and((results[0]is not None)is valid))
header_case('header_valid',raw[:33])
for n in [0,1,8,16,24,32,34]:header_case('header_length_'+str(n),raw[:n],False)
header_case('bad_signature',b'x'+raw[1:33],False);header_case('bad_CRC',raw[:32]+bytes([raw[32]^1]),False);header_case('wrong_dimensions',raw[:33],False,[15,8])
for key,value in [('depth',16),('color',6),('compression',1),('filtering',1),('interlace',1)]:header_case('unsupported_'+key,png(**{key:value})[:33],False)

counter=0
def fixture(name,change=None,metadata_raw=None,source_raw=None):
 global counter
 stem=Q+'/case_'+str(counter);counter+=1;source=stem+'_source.png';image=raw if source_raw is None else source_raw;io.local(source).open('xb').write(image);p=dict(s,source=source,source_SHA256=io.sha(source),source_bytes=len(image),observation=stem+'_metadata.json',pixels=[16,8],packet=stem+'_packet');obs=dict(PDF_page=13,path=source,pixels=[16,8],sha256=p['source_SHA256'],figures=[dict(slot=i,whole=[2*(i-1),0,2*i,2],confidence='MEDIUM',label='OWNED_WITHHELD_CANARY')for i in range(1,7)])
 if change:change(obs)
 if metadata_raw is None:io.write(p['observation'],obs)
 else:io.local(p['observation']).open('xb').write(metadata_raw(obs))
 c=dict(problem=p,metadata_bytes=io.local(p['observation']).stat().st_size,metadata_SHA256=io.sha(p['observation']));return stem,c

mutations=[('positive',None,True),('missing_case',lambda v:v['figures'].pop(),False),('extra_case',lambda v:v['figures'].append(copy.deepcopy(v['figures'][0])),False),('duplicate_slot',lambda v:v['figures'][1].update(slot=1),False),('bool_slot',lambda v:v['figures'][0].update(slot=True),False),('unknown_slot',lambda v:v['figures'][0].update(slot=7),False),('promoted_confidence',lambda v:v['figures'][0].update(confidence='HIGH'),False),('missing_confidence',lambda v:v['figures'][0].pop('confidence'),False),('negative_box',lambda v:v['figures'][0].update(whole=[-1,0,2,2]),False),('outside_box',lambda v:v['figures'][0].update(whole=[0,0,17,2]),False),('zero_box',lambda v:v['figures'][0].update(whole=[0,0,0,2]),False),('bool_box',lambda v:v['figures'][0].update(whole=[False,0,2,2]),False),('float_box',lambda v:v['figures'][0].update(whole=[0.0,0,2,2]),False),('duplicate_boxes',lambda v:v['figures'][1].update(whole=[0,0,2,2]),False),('wrong_page',lambda v:v.update(PDF_page=14),False),('wrong_path',lambda v:v.update(path='other'),False),('wrong_source_hash',lambda v:v.update(sha256='0'*64),False),('wrong_pixels',lambda v:v.update(pixels=[17,8]),False)]
for name,change,valid in mutations:
 stem,c=fixture(name,change);values=[]
 for fn in [selectA,selectB]:
  try:value=fn(c)
  except Exception:value=None
  values.append(value)
 check('selector_'+name,values[0]==values[1]and((values[0]is not None)is valid))
for name,fn in [('duplicate_JSON',lambda v:json.dumps(v).replace('"PDF_page": 13','"PDF_page": 13, "PDF_page": 13',1).encode()),('nonfinite',lambda v:json.dumps(v).replace('"PDF_page": 13','"PDF_page": NaN',1).encode()),('surrogate',lambda v:json.dumps(v).replace('OWNED_WITHHELD_CANARY','\\ud800',1).encode()),('invalid_UTF8',lambda v:json.dumps(v).encode()+b'\xff')]:
 stem,c=fixture(name,metadata_raw=fn);values=[]
 for fun in [selectA,selectB]:
  try:val=fun(c)
  except Exception:val=None
  values.append(val)
 check('selector_'+name,values==[None,None])

def flow(name,faults=None,source_raw=None,change=None):
 stem,c=fixture(name,change,source_raw=source_raw);c['faults']=faults or {};cfg=stem+'_config.json';io.write(cfg,c);a=run(cfg,stem+'_run',True);io.write(stem+'_audit.json',a)
 if faults:
  f=next(iter(faults.values()));ok=(a['status']=='WITNESS_DISAGREEMENT'and not a['packet_ready'])if f=='disagreement'else(not a['packet_ready']and(a['P0']!='PASS_SCOPED_PROVENANCE'if 'packet'not in faults else a['status']=='PACKET_CONTRACT_REFUSAL'))
 elif source_raw is not None or change is not None:ok=not a['packet_ready']and a['P0']!='PASS_SCOPED_PROVENANCE'
 else:ok=a['P0']=='PASS_SCOPED_PROVENANCE'and a['packet_ready']and a['case_count']==6 and a['source_copy_byte_equal']and a['input_identity_after']
 check('flow_'+name,ok);return a
positive=flow('complete_positive')
flow('header_refusal',source_raw=b'OWNED_BAD_HEADER');flow('metadata_refusal',change=lambda v:v['figures'].pop())
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','wrong_pid','input_mutation']:flow(role+'_'+fault,{role:fault})
for mutation in ['copy_truncate','copy_append','extra_file','case_omission','case_coordinate','public_leak','answered_form','promoted_observer','custodian_map']:flow('packet_'+mutation,{'packet':mutation})
for name,change in [('false_source_size',lambda c:c['problem'].update(source_bytes=c['problem']['source_bytes']+1)),('source_cap',lambda c:c['problem'].update(source_bytes=8*2**20+1)),('false_source_hash',lambda c:c['problem'].update(source_SHA256='0'*64)),('outside_source',lambda c:c['problem'].update(source='results/E807/v1/render/pages/page-13.png')),('outside_packet',lambda c:c['problem'].update(packet='research/outside_qualification')),('false_metadata_size',lambda c:c.update(metadata_bytes=c['metadata_bytes']+1)),('false_metadata_hash',lambda c:c.update(metadata_SHA256='0'*64)),('metadata_cap',lambda c:c.update(metadata_bytes=2**20+1)),('bool_dimensions',lambda c:c['problem'].update(pixels=[True,8])),('changed_slot_order',lambda c:c['problem'].update(slot_order=[1,2,3,4,5,6])),('promoted_reviewer_count',lambda c:c['problem'].update(actual_reviewer_count=1))]:
 stem,c=fixture(name);change(c)
 try:io.validate(c,True);ok=False
 except Exception:ok=True
 check('input_gate_'+name,ok)
out=io.render(positive);check('public_no_source_or_answers',len(out)<=2048 and b'OWNED_WITHHELD_CANARY'not in out and b'whole_form_support'not in out and b'case_01'not in out);ret=dict(exit_code=0,output=out.decode());check('exact_receipt',io.exact_return(ret,out))
for change in [dict(exit_code=1),dict(output=out.decode()[:-1]),dict(session_id=99)]:
 try:io.exact_return(dict(ret,**change),out);ok=False
 except Exception:ok=True
 check('receipt_refusal_'+str(len(checks)),ok)
io.storage();paths=[p.relative_to(R).as_posix()for p in io.local(Q).rglob('*')if p.is_file()]+[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP013*.py')]+[p.relative_to(R).as_posix()for p in io.local(io.TEMPLATES).glob('*')if p.is_file()];io.write('data/metadata/OP013_qualification.json',dict(utc=io.now(),status='PASS',checks=len(checks),cases=checks,bindings={p:io.sha(p)for p in paths},owned_binary_and_metadata_only=True,actual_source_copy_started=False,actual_reviewer_count=0,all_owned_children_ended=True));print('OP013 header/copy/geometry/blank-form/process qualification PASS; '+str(len(checks))+' checks, no actual source copy or reviewer.')
