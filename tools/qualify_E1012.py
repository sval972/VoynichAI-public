from pathlib import Path
import sys,hashlib,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1012_io as io
from tools.E1012_decode_A import decode as A
from tools.E1012_decode_B import decode as B
from tools.E1012_owned_fixtures import make,container,chunk
from tools.E1012_driver import run
Q=io.BASE+'/qualification/v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);cases=[]
 for width,height in [(1,1),(7,9),(8,7),(9,8),(17,17),(105,105),(128,128)]:
  for kind in range(5):
   for pattern in range(3):
    raw,expected,packed,filters=make(width,height,kind,pattern,padding=1,split=True);a=A(raw);b=B(raw);assert a['condition'] is True and b['condition'] is True and a['plane']==b['plane']==expected and b['packed']==packed and b['filters']==a['filters']==bytes([kind])*height
    name='good_'+str(len(cases));p=Q+'/'+name+'.png';ep=Q+'/'+name+'_expected.bin';io.local(p).open('xb').write(raw);io.local(ep).open('xb').write(expected);cases.append(dict(name=name,source=p,SHA256=io.sha(p),expected_plane=ep,expected_SHA256=io.sha(ep),width=width,height=height,filter=kind,pattern=pattern,condition=True,pass_check=True))
 raw,plane,packed,data=make(17,9,4);base_payload=zlib.compress(data);header=raw[:33]
 def stream(payload):return header+chunk(b'IDAT',payload)+chunk(b'IEND',b'')
 bad=[('CRC',raw[:-1]+bytes([raw[-1]^1]),False),('signature',b'X'+raw[1:],False),('short_stream',stream(base_payload[:-1]),False),('bad_stream',stream(b'notzlib'),False),('extra_zlib',stream(base_payload+b'X'),False),('second_stream',stream(base_payload+zlib.compress(b'')),False),('short_rows',container(17,9,data[:-1]),False),('overflow',container(17,9,data+b'X'),None),('filter5',container(17,9,b'\x05'+data[1:]),False),('transparency',container(17,9,data,extra=chunk(b'tRNS',b'\0\0')),None),('compressed_metadata',container(17,9,data,extra=chunk(b'zTXt',b'a\0\0'+zlib.compress(b'b'))),None),('RGB',container(17,9,data,depth=8,color=2),None),('depth2',container(17,9,data,depth=2),None),('interlace',container(17,9,data,interlace=1),None),('129width',container(129,9,data),None),('oversize',b'X'*65537,None),('trailing_entity',raw+b'X',False),('no_IDAT',header+chunk(b'IEND',b''),False),('uncompressed_text',container(17,9,data,extra=chunk(b'tEXt',b'a\0b')),True),('stored_deflate',stream(zlib.compress(data,0)),True)]
 for name,blob,expected in bad:
  a=A(blob);b=B(blob);assert a['condition'] is expected and b['condition'] is expected,(name,a.get('condition'),b.get('condition'),a.get('error'),b.get('error'))
  if expected is True:assert a['plane']==b['plane']==plane
  p=Q+'/'+name+'.bin';io.local(p).open('xb').write(blob);cases.append(dict(name=name,source=p,SHA256=io.sha(p),condition=expected,pass_check=True))
 assert A(raw,(105,105))['condition'] is None and B(raw,(105,105))['condition'] is None
 process=[]
 scenarios=[(None,None)]+[(role,fault) for role in ['A','B'] for fault in ['failure','missing','deadline','disagreement','ledger_mutation','ledger_truncation','ledger_cap','file_missing','file_mutation','input_mutation','plane_missing','plane_mutation']]
 for index,(role,fault) in enumerate(scenarios):
  q=Q+'/process/'+str(index);io.local(q).mkdir(parents=True);inputs={}
  for witness in ['A','B']:
   es=[]
   for ordinal in range(8):
    p=q+'/'+witness+'_'+str(ordinal)+'.bin';io.local(p).open('xb').write(raw);es.append(dict(ordinal=ordinal,slot=0,path=p,bytes=len(raw),SHA256=io.sha(p)))
   inputs[witness]=es
  config=q+'/config.json';io.write(config,dict(inputs=inputs,expected=None,faults={} if role is None else {role:fault}));audit=run(config,q+'/run',True);io.write(q+'/audit.json',audit)
  if role is None:assert audit['prediction_pass'] is True and audit['secondary_prediction_pass'] is True and audit['complete_valid_sample_planes_identical'] is True
  else:assert audit['prediction_pass'] is None and audit['projection'] is None,(role,fault,audit['P0'])
  assert audit['all_owned_children_ended'];process.append(dict(role=role,fault=fault,pass_check=True))
 for name,blob,expected,secondary in [('negative',bad[0][1],False,None),('unsupported',bad[9][1],None,None),('onevalue',make(17,9,0,0)[0],True,False)]:
  q=Q+'/'+name+'_pipeline';io.local(q).mkdir();inputs={}
  for role in ['A','B']:
   es=[]
   for i in range(8):
    p=q+'/'+role+'_'+str(i)+'.bin';io.local(p).open('xb').write(blob);es.append(dict(ordinal=i,slot=0,path=p,bytes=len(blob),SHA256=io.sha(p)))
   inputs[role]=es
  config=q+'/config.json';io.write(config,dict(inputs=inputs,expected=None));audit=run(config,q+'/run',True);io.write(q+'/audit.json',audit);assert audit['P0']=='PASS_SCOPED_PROVENANCE' and audit['prediction_pass'] is expected and audit['secondary_prediction_pass'] is secondary;process.append(dict(name=name,pass_check=True))
 paths=['tools/E1012_io.py','tools/E1012_decode_A.py','tools/E1012_decode_B.py','tools/E1012_owned_fixtures.py','tools/E1012_worker.py','tools/E1012_driver.py','tools/qualify_E1012.py','tools/E1010_PNG_A.py','tools/E1010_PNG_B.py','tools/E1010_crc_B.py','tools/E1010_process_tree_v2.py','tools/E1011_git_batches.py']
 io.write('data/metadata/E1012_qualification.json',dict(utc=io.now(),status='PASS',decoder_cases=cases,process_cases=process,owned_expected_planes_are_third_oracle=True,actual_source_pixel_decodes=0,bindings={p:io.sha(p) for p in paths}));print('E1012 owned pixel/codec/process qualifications PASS; source pixels not decoded.')
if __name__=='__main__':main()
