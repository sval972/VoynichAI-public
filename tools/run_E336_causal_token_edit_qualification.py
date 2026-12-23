from pathlib import Path
from fractions import Fraction as F
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E336_edit_control_spec import *
from tools.E282_process_memory import memory
from src.statistics.causal_token_edit_probability import CausalTokenEditModel,EndingContextModel,conditional_word_mixture
T=time.perf_counter();reg=load('data/metadata/E336_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E336/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E336_causal_token_edit_probability'));assert test.wasSuccessful() and test.testsRun==32;dump(R/'fixtures.json',dict(tests=32,failures=0,errors=0,pass_=True));cases=rows=identities=0
for ci,case in enumerate(CASES):
 edit=CausalTokenEditModel(ALPHABET,ACTION_ALPHA,EMISSION_ALPHA).fit(case['pairs']);ending=EndingContextModel(ALPHABET,STRENGTH).fit(case['pairs']);raw=ending.base
 snapshot=dict(name=case['name'],pairs=case['pairs'],alignments=edit.alignments,action_counts={k:dict(sorted(v.items())) for k,v in sorted(edit.action_counts.items())},emission_counts={k:dict(sorted(v.items())) for k,v in sorted(edit.emission_counts.items())},ending_first_counts={k:dict(sorted(v.items())) for k,v in sorted(ending.first_counts.items())},source_counts2=[dict(role=r,context=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(raw.counts.items())],source_counts1=[dict(role=r,previous=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(raw.first_counts.items())],source_counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(raw.unigram_counts.items())],source_character_EOS_events=raw.total_training_characters,edit_stop_bound=edit.stop_lower_bound(),raw_stop_bound=raw.stop_probability_lower_bound(),ending_stop_bound=ending.stop_lower_bound());dump(R/f'fit_{ci}.json',encode(snapshot));records=[];emission_rows=[];mass=[]
 for previous in PREVIOUS:
  er=edit.next_emission_rows(previous)
  for start,r in enumerate(er):emission_rows.append(dict(previous=previous,start_input=start,stop=r['stop'],emissions=[dict(next_input=i,character=c,probability=p) for (i,c),p in sorted(r['emissions'].items())]));rows+=1
  local=[]
  for target in WORDS:
   ep=edit.word_probability(previous,target);ending_p=ending.word_probability(previous,target);raw_p=raw.canonical_probability(target,'OTHER');mixed=conditional_word_mixture(ending,edit,previous,target,MIX_WEIGHT);edit_prefix=edit.prefix_probability(previous,target);ending_prefix=ending.prefix_probability(previous,target);raw_prefix=raw.prefix_probability(target,'OTHER');word=dict(RAW=raw_p,ENDING=ending_p,EDIT=ep,MIX=mixed);prefix=dict(RAW=raw_prefix,ENDING=ending_prefix,EDIT=edit_prefix,MIX=(1-MIX_WEIGHT)*ending_prefix+MIX_WEIGHT*edit_prefix);assert all(p>0 for p in word.values());states=edit.prefix_state_masses(previous,target);assert ep==sum((p*er[i]['stop'] for i,p in states.items()),F());record=dict(previous=previous,target=target,word=word,prefix=prefix);records.append(record);local.append(record);cases+=1
  for name in ('RAW','ENDING','EDIT','MIX'):
   completed=sum((r['word'][name] for r in local if len(r['target'])<4),F());surviving=sum((r['prefix'][name] for r in local if len(r['target'])==4),F());assert completed+surviving==1;mass.append(dict(previous=previous,density=name,complete_through3=completed,surviving4=surviving,total=completed+surviving));identities+=1
 savegz(R/f'probabilities_{ci}.jsonl.gz',encode(records));savegz(R/f'emission_rows_{ci}.jsonl.gz',encode(emission_rows));savegz(R/f'mass_identities_{ci}.jsonl.gz',encode(mass));dump(R/'progress.json',dict(fits=ci+1,cases=cases,effective_rows=rows,mass_identities=identities,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert (cases,rows,identities)==(1395,147,180);elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',fits=3,fit_pairs=13,cases=1395,word_probabilities=5580,prefix_probabilities=5580,effective_rows=147,mass_identities=180,scientific_fixtures=32,seconds=elapsed,memory=mem,operational=elapsed<=300 and mem['peak_working_set_bytes']<2**30,no_native_counts_or_copying_identification=True,registration_sha256=sha('data/metadata/E336_preregistration.json')));print('1,395 artificial causal-edit/ending cases and exact survival identities saved')
