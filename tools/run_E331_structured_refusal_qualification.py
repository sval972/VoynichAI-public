from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E331_control_spec import *
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence
from src.statistics.literal_map_output_view import LiteralMapOutputView
from src.statistics.structured_sequence_refusal import structured_family_refusal
T=time.perf_counter();reg=load('data/metadata/E331_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E331/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E331_structured_sequence_refusal'));assert test.wasSuccessful() and test.testsRun==16
dump(R/'fixtures.json',dict(tests=16,failures=0,errors=0,pass_=True));profiles=[];base_count=0
identity=KEYS[0];inverse_base={g:c for c,g in identity.items()}
for ei,epsilon in enumerate(EPSILONS):
 for si,wc in enumerate(SOURCES):
  view=LiteralMapOutputView(A,identity);units,rules=view.canonical_channel(GLYPHS,());reverse=CompactSourceReverseEvidence(UnicodeEOSWordSource(wc,2,ALPHA),units,BOUND,background=epsilon)
  base=[reverse.analyze(view.canonicalize(obs),moments=False)['evidence'] for obs in OBS];normalizer=sum(base,F());base_count+=1
  savegz(R/f'base_{ei}_{si}.jsonl.gz',encode([dict(source=si,epsilon=epsilon,identity_key=identity,bins=base,normalizer=normalizer)]))
  for ki,key in enumerate(KEYS):
   inverse={g:c for c,g in key.items()};indices=[OBS.index(''.join(identity[inverse[g]] for g in obs)) for obs in OBS];bins=[base[i] for i in indices];row=[p/normalizer for p in bins]
   assert min(row)>0 and sum(row,F())==1
   profiles.append(dict(index=48*ei+24*si+ki,epsilon_index=ei,epsilon=epsilon,source=si,key_index=ki,literal_map=key,word_counts=wc,bins=bins,normalizer=normalizer,conditional=row,description_multiplicity=MULTIPLICITY))
  dump(R/'progress.json',dict(base_profiles=base_count,profiles=len(profiles),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
savegz(R/'alternative_profiles.jsonl.gz',encode(profiles));nodes=0
for ci,case in enumerate(CASES):
 rows=[];width=len(case['rows'][0]);alternative=alternative_rows(width)
 for n in range(case['length']+1):
  for obs in product(range(width),repeat=n):
   records=[structured_family_refusal(case['rows'],alternative,obs,threshold=t,multiplicities=(3,1),structured_weight=w) for w in WEIGHTS for t in THRESHOLDS]
   rows.append(dict(observations=obs,records=records));nodes+=1
 savegz(R/f'case_{ci}.jsonl.gz',encode(rows));dump(R/'progress.json',dict(base_profiles=base_count,profiles=len(profiles),null_cases=ci+1,nodes=nodes,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
assert len(profiles)==432 and base_count==18 and nodes==982
elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',profiles=432,bins=9072,base_profiles=18,labelled_alternative_descriptions=10368,description_multiplicity=24,nodes=nodes,records=982*9,scientific_fixtures=16,seconds=elapsed,memory=mem,operational=elapsed<=900 and mem['peak_working_set_bytes']<2**30,registration_sha256=sha('data/metadata/E331_preregistration.json'),epsilon_is_action_weight_not_error_probability=True,no_native_or_power_claim=True));print('432 supplied alternative profiles and 982 exact mixture prefix nodes saved')
