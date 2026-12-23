from pathlib import Path
import sys,json,struct,copy,hashlib,gzip,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E877_io as io,E877_reference as q
OUT=io.BASE+'/qualification/algorithms';io.local(OUT).mkdir(parents=True);cases=[]
mapping,order=q.byte_map();assert len(mapping)==len(set(mapping.values()))==len(order)==len(set(order))==256 and mapping[0]==chr(256) and mapping[32]==chr(288) and mapping[127]==chr(289) and mapping[160]==chr(322) and mapping[173]==chr(323) and mapping[33]=='!' and mapping[255]=='ÿ';cases.append('256_byte_map_hand_anchors_unique')
base=q.table(b'SYNTHETIC HEADER\n',0);assert base['vocab_size']==514 and base['encoder']['a</w>']==320 and base['BOS']==512 and base['EOS']==513;cases.append('seed_endword_special_slot_oracle')
assert q.lexer('A.--B\tC  D')==['a','.--','b','c','d'];cases.append('ASCII_lower_whitespace_punctuation_group_oracle')
assert q.encode(['','A','A. B-C'],base,8)==[[512,513,0,0,0,0,0,0],[512,320,513,0,0,0,0,0],[512,320,269,321,268,322,513,0]];cases.append('empty_letters_punctuation_full_ID_oracles')
assert q.encode([' '.join(['A']*80)],base,4)==[[512,320,320,513]];cases.append('overlong_truncate_final_EOS_oracle')
merged=q.table(b'SYNTHETIC\na b</w>\n',1);assert q.encode(['AB'],merged,5)==[[513,512,514,0,0]];cases.append('single_merge_ID_oracle')
for label,word,ranks,wanted in [('nonoverlap','aaaa',{('a','a'):0},['aa','a','a</w>']),('rank_priority','abc',{('a','b'):1,('b','c</w>'):0},['a','bc</w>']),('multi_step','abab',{('a','b'):0,('a','b</w>'):1,('ab','ab</w>'):2},['abab</w>']),('empty','',{},[])]:assert q.merge_word(word,ranks)==wanted;cases.append(label)
for text in ['a1',"a'b",'a&b','é','a\x00b']:
 try:q.lexer(text)
 except ValueError:cases.append('unadmitted_ASCII_'+repr(text))
 else:raise AssertionError(text)
for label,raw,n in [('duplicate_pairs',b'H\na b\na b\n',2),('vocab_collision',b'H\nab c\na bc\n',2),('pair_arity',b'H\na b c\n',1),('short_table',b'H\n',2),('row_bound',b'H\n'+b'a'*1025,1),('utf8',b'\xff',0)]:
 try:q.table(raw,n)
 except (ValueError,UnicodeError):cases.append(label)
 else:raise AssertionError(label)
plain=b'SYNTHETIC HEADER\n';gz=gzip.compress(plain,mtime=0)
for label,raw,plainsha in [('wrong_compressed',gz,'0'*64),('truncated_gzip',gz[:-8],hashlib.sha256(plain).hexdigest()),('multiple_members',gz+gz,hashlib.sha256(plain).hexdigest()),('invalid_gzip',b'NOT_A_GZIP',hashlib.sha256(plain).hexdigest())]:
 try:q.asset_table(raw,hashlib.sha256(raw).hexdigest(),plainsha)
 except (ValueError,zlib.error):cases.append(label)
 else:raise AssertionError(label)
huge=b'x'*(2**23+1);compressed=gzip.compress(huge,mtime=0)
try:q.asset_table(compressed,hashlib.sha256(compressed).hexdigest(),hashlib.sha256(huge).hexdigest())
except ValueError:cases.append('gzip_expansion_cap')
else:raise AssertionError('expansion cap')
expected=dict(key='probe',dtype='F32',shape=[2,3],values=[[.25,-.5,1.5],[2.,0.,-3.5]],metadata={'source':'SYNTHETIC_E877_ONLY'});header={'probe':{'dtype':'F32','shape':[2,3],'data_offsets':[0,24]},'__metadata__':expected['metadata']};payload=struct.pack('<6f',.25,-.5,1.5,2.,0.,-3.5)
def packed(h=header,b=payload):
 raw=json.dumps(h,separators=(',',':'),allow_nan=False).encode('utf8');return raw_header(raw,b)
def raw_header(raw,b=payload):
 raw+=b' '*(-len(raw)%8);return struct.pack('<Q',len(raw))+raw+b
good=packed();result=q.safetensors(good,expected);assert result['strict_bytes_pass'] and result['values']==expected['values'] and result['payload_bytes']==24;cases.append('synthetic_F32_bytes_shape_metadata_oracle')
mutations=[('dtype',lambda h:h['probe'].__setitem__('dtype','F64')),('shape',lambda h:h['probe'].__setitem__('shape',[3,2])),('float_shape',lambda h:h['probe'].__setitem__('shape',[2.,3])),('short_offsets',lambda h:h['probe'].__setitem__('data_offsets',[0,23])),('bool_offsets',lambda h:h['probe'].__setitem__('data_offsets',[False,24])),('metadata',lambda h:h.__setitem__('__metadata__',{'source':'WRONG'})),('extra_tensor',lambda h:h.__setitem__('extra',h['probe'])),('missing_metadata',lambda h:h.pop('__metadata__')),('nonobject_tensor',lambda h:h.__setitem__('probe',None))]
for label,alter in mutations:
 h=copy.deepcopy(header);alter(h)
 try:q.safetensors(packed(h),expected)
 except ValueError:cases.append('SF_'+label)
 else:raise AssertionError(label)
bads=[('extra_payload',good+b'X'),('short_payload',good[:-1]),('wrong_value',packed(b=struct.pack('<6f',.5,-.5,1.5,2.,0.,-3.5))),('negative_zero',packed(b=struct.pack('<6f',.25,-.5,1.5,2.,-0.,-3.5))),('binary_nan',packed(b=struct.pack('<6f',float('nan'),-.5,1.5,2.,0.,-3.5))),('duplicate_key',raw_header(b'{"probe":{},"probe":{}}')),('nonfinite_JSON',raw_header(b'{"value":NaN}')),('overflow_JSON',raw_header(b'{"value":1e309}')),('surrogate_JSON',raw_header(b'{"value":"\\ud800"}')),('invalid_UTF8',raw_header(b'{"value":"\xff"}')),('first_header_byte',raw_header(b' '+json.dumps(header).encode())),('zero_header',struct.pack('<Q',0)+payload),('unaligned_header',struct.pack('<Q',7)+b'{}     '+payload),('large_header',struct.pack('<Q',4097)+b'{}'+payload),('huge_header',struct.pack('<Q',2**63)+b'{}'+payload),('short_file',b'')]
for label,raw in bads:
 try:q.safetensors(raw,expected)
 except (ValueError,UnicodeError,struct.error):cases.append('SF_'+label)
 else:raise AssertionError(label)
for label,raw in [('duplicate',b'{"a":1,"a":2}'),('nonfinite',b'{"a":NaN}'),('overflow',b'{"a":1e309}'),('surrogate',b'{"a":"\\ud800"}')]:
 try:q.strict_json(raw)
 except ValueError:cases.append('strictJSON_'+label)
 else:raise AssertionError(label)
io.local(OUT+'/synthetic_probe.safetensors').open('xb').write(good)
assert not any(n in sys.modules for n in ['torch','torchvision','open_clip','timm','numpy','PIL','safetensors','sentencepiece'])
io.write(io.BASE+'/qualification_algorithms.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,no_actual_BPE_asset_or_source_images_weights_model_native_used=True,no_target_imports=True,hand_expected_ASCII_IDs_and_F32_bytes=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
