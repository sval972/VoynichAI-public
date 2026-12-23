from pathlib import Path
import sys,math,struct,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E893_io as io
from tools.E893_scores import matrix,cosine,decisions,row_order,maxabs
from tools.E893_masks import producer,reference,verify,boxes
from tools.E883_reference import table,encode
io.local(io.BASE).mkdir(parents=True,exist_ok=True);cases=[]
for w,h in [(1,1),(3,7),(10,10),(11,17),(29,13)]:
 data=bytes((i*17)%251 for i in range(w*h*3));saved=data;p=producer(data,w,h);q=reference(data,w,h);assert p==q and verify(data,p,w,h) and data==saved;cases.append('owned_exact_mask_'+str(w)+'x'+str(h))
assert boxes(732,1254)==[(475,0,732,189),(0,1090,732,1254)];cases.append('registered_frame_mask_halfopen_analytic_coordinates')
data=bytes(range(36));correct=producer(data,4,3)
for bad in [correct[:-1],b'\x00'*len(correct)]:
 try:verify(data,bad,4,3)
 except ValueError:pass
 else:raise AssertionError('mask corruption')
cases.append('mask_short_or_corrupt_refused')
for w,h in [(0,1),(1,0),(True,2),(1.5,2)]:
 for fn in [producer,reference]:
  try:fn(b'',w,h)
  except (ValueError,TypeError):pass
  else:raise AssertionError('dimensions')
 cases.append('invalid_mask_dimensions_'+str(w)+'_'+str(h))
basis=[[1. if i==j else 0. for i in range(4)]for j in range(4)];images=[basis[i%4]for i in range(12)]+[[1.,1.,1.,1.]];images*=2;scores=cosine(images,basis);plates=[361,362,363,364];d=decisions(scores,plates);assert d['primary_pass'] and d['counts']==dict(RAW=4,MASKED=4,TEXT_ONLY=4) and len(d['rows'])==26 and not d['rows'][12]['unique'];cases.append('analytic_orthogonal_control_primary_pass_and_blank_tie')
scaled=cosine([[7*x for x in row]for row in images],[[3*x for x in row]for row in basis]);assert maxabs(scores,scaled)<1e-15;cases.append('positive_scale_cosine_invariance')
bad=copy.deepcopy(scores);bad[0]=[0.,1.,0.,0.];d=decisions(bad,plates);assert not d['primary_pass'] and d['counts']['RAW']==3;cases.append('one_RAW_error_fails_whole_primary')
bad=copy.deepcopy(scores);bad[4]=[1.,1.,0.,0.];assert not decisions(bad,plates)['primary_pass'];cases.append('one_MASKED_tie_fails_whole_primary')
bad=copy.deepcopy(scores);bad[0]=[1e-7,0.,0.,0.];assert not decisions(bad,plates)['primary_pass'];bad[0][0]=math.nextafter(1e-7,math.inf);assert decisions(bad,plates)['primary_pass'];cases.append('strict_margin_boundary_and_next_float')
bad=copy.deepcopy(scores)
for i in [8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25]:bad[i]=[0.,0.,0.,0.]
assert decisions(bad,plates)['primary_pass'];bad[0]=[0.,0.,0.,0.];assert not decisions(bad,plates)['primary_pass'];cases.append('diagnostics_cannot_rescue_or_invalidate_primary')
for source in [b'',b'\x00'*7,struct.pack('<f',float('nan')),struct.pack('<f',float('inf'))]:
 try:matrix(source,1,1)
 except ValueError:pass
 else:raise AssertionError('matrix refusal')
cases.append('exact_bytes_nonfinite_matrix_refusals')
assert matrix(struct.pack('<4f',1.,2.,3.,4.),2,2)==[[1.,2.],[3.,4.]];cases.append('LE_F32_matrix_roundtrip')
for a,b in [([[0.,0.]],[[1.,0.]]),([[float('nan')]],[[1.]]),([[1.,2.]],[[1.]])]:
 try:cosine(a,b)
 except ValueError:pass
 else:raise AssertionError('vector refusal')
cases.append('zero_nonfinite_unequal_vectors_refused')
for v in [scores[:-1],[row+[0.]for row in scores],[[float('nan')]*4]*26,[[2.]*4]*26]:
 try:decisions(v,plates)
 except ValueError:pass
 else:raise AssertionError('score refusal')
cases.append('score_shape_nonfinite_range_refusals')
definition=table(b'SYNTHETIC HEADER\n',0);tokens=encode(['ABC XYZ. A-B.',''],definition,77);assert all(len(row)==77 and row[0]==512 and row.count(513)==1 and all(x==0 for x in row[row.index(513)+1:])for row in tokens);cases.append('owned_restricted_ASCII_tokenizer_BOS_EOS_padding')
for s in ['123','A&B','\u03b1','A/B']:
 try:encode([s],definition,77)
 except ValueError:pass
 else:raise AssertionError('unsupported prompt')
cases.append('unsupported_ASCII_reference_input_refused')
assert not any(n in sys.modules for n in ['PIL','torch','open_clip','numpy']);io.write(io.BASE+'/qualification_math.json',dict(utc=io.now(),status='PASS',case_count=len(cases),cases=cases,actual_source_control_realprompt_weight_model_use=0));print(json.dumps(dict(status='PASS',math_mask_token_cases=len(cases))))
