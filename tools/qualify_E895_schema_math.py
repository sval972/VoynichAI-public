from pathlib import Path
import sys,copy,json,struct,math
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E895_io as io
from tools.E895_schema import complete,reference,verify,canonical,validate_required,reachable_keys
from tools.E895_alternate import decode,score
from tools.E893_scores import cosine,maxabs,decisions
io.local(io.BASE).mkdir(parents=True,exist_ok=True);controller=io.read(io.REG);original=io.read(controller['original_configuration_path']);declared=io.read(controller['completed_configuration_path']);cm=io.read('data/metadata/E895_configuration_completion.json');keys=set(cm['required_production_keys']);cases=[]
assert complete(original,controller['declared_additions'])==reference(original,controller['declared_additions'])==declared;assert verify(original,declared)and validate_required(declared,keys);cases.append('actual_declared_production_schema_independent_completion')
try:validate_required(original,keys)
except ValueError:cases.append('unaltered_actual_original_configuration_missing_keys_refused')
else:raise AssertionError('missing source keys')
for additions in [{'tokenizer_BOS':49406},{'tokenizer_BOS':True,'tokenizer_EOS':49407},{'tokenizer_BOS':49405,'tokenizer_EOS':49407},{'tokenizer_BOS':49406,'tokenizer_EOS':49407,'EXTRA':1}]:
 for fn in [complete,reference]:
  try:fn(original,additions)
  except (ValueError,KeyError,TypeError):pass
  else:raise AssertionError('additions')
 cases.append('invalid_additions_'+str(len(cases)))
for fn in [complete,reference]:
 try:fn(declared,controller['declared_additions'])
 except ValueError:cases.append(fn.__name__+'_existing_key_conflict_refused')
 else:raise AssertionError('conflict')
for label,edit in [('old_field',lambda r:r.__setitem__('primary_margin',.01)),('nested_source_heading',lambda r:r['design']['items'][0]['source_heading'].__setitem__('text','OWNED_CHANGED')),('extra_key',lambda r:r.__setitem__('UNDECLARED',True))]:
 v=copy.deepcopy(declared);edit(v)
 try:verify(original,v)
 except ValueError:cases.append('configuration_change_refused_'+label)
 else:raise AssertionError(label)
assert canonical(original)==cm['original_semantic_SHA256'];cases.append('original_nested_configuration_not_mutated')
toy="def sample(reg,synthetic=False):\n a=reg['FAKE_ONLY'] if synthetic else reg['REAL']\n b=reg['BOTH']\n";assert reachable_keys(toy,{'sample'})=={'REAL','BOTH'};cases.append('static_schema_excludes_unreachable_synthetic_branch')
assert not any(k.startswith('qualification_')for k in keys)and set(keys)-set(original)=={'tokenizer_BOS','tokenizer_EOS'};cases.append('actual_core_schema_gap_exact_not_masked_by_fake_configuration')
for rows in [[[1.,0.],[0.,1.]],[[1e30,-1e30],[.25,.5]],[[.1,.2,.3],[.2,-.4,.5]]]:
 assert maxabs(score(rows,rows),cosine(rows,rows))<=1e-12;cases.append('independent_hypot_vs_frozen_fsum_'+str(len(rows[0])))
raw=struct.pack('<4f',.25,-.5,1.,2.);assert decode(raw,2,2)==[[.25,-.5],[1.,2.]];cases.append('independent_LE_F32_decode')
for raw in [b'',struct.pack('<f',float('nan')),struct.pack('<f',float('inf'))]:
 try:decode(raw,1,1)
 except ValueError:pass
 else:raise AssertionError('decode')
cases.append('bad_size_nonfinite_decode_refused')
for a,b in [([[0.,0.]],[[1.,0.]]),([[float('nan')]],[[1.]]),([[1.,2.]],[[1.]])]:
 try:score(a,b)
 except ValueError:pass
 else:raise AssertionError('score')
cases.append('zero_nonfinite_dimension_reference_refusals')
basis=[[float(i==j)for i in range(4)]for j in range(4)];images=([basis[i%4]for i in range(12)]+[[1.]*4])*2;assert decisions(score(images,basis),[361,362,363,364])['primary_pass'];images[0]=basis[1];assert not decisions(score(images,basis),[361,362,363,364])['primary_pass'];cases.append('unchanged_primary_criterion_pass_and_single_miss_fail')
assert not any(n in sys.modules for n in ['PIL','torch','open_clip','numpy']);io.write(io.BASE+'/qualification_schema_math.json',dict(utc=io.now(),status='PASS',case_count=len(cases),cases=cases,actual_role_payloads_BPEbody_model_or_scores=0,actual_configuration_metadata_only=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
