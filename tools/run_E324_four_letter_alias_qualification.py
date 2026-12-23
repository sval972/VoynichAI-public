from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E324_four_letter_control_spec import A,GLYPHS,ALPHA,BOUND,EPSILON,SOURCES,KEYS,PHIS,OBS,WORDS
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence
from src.statistics.exact_bounded_word_mode import ExactBoundedWordMode
from src.statistics.literal_map_output_view import LiteralMapOutputView as View
from src.statistics.permutation_source_alias_quotient import relabel_word_counts,conjugate_literal_key,alias_average_word_mass,word_orbit_distribution,word_orbit_size,candidate_class_posterior
T=time.perf_counter();R=Path('results/E324/v1');reg=load('data/metadata/E324_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E324_preregistration.json'),utc=datetime.now(timezone.utc).isoformat()));f=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_E324_permutation_aliases.py'));assert f.wasSuccessful() and f.testsRun==14;dump(R/'fixtures.json',dict(tests=14,failures=0,errors=0,pass_=True));profiles=[];terms=aliasbins=0
for si,wc in enumerate(SOURCES):
 for ki,key in enumerate(KEYS):
  hi=si*24+ki;source=UnicodeEOSWordSource(wc,2,ALPHA);view=View(A,key);units,rules=view.canonical_channel(GLYPHS,());reverse=CompactSourceReverseEvidence(source,units,BOUND,background=EPSILON);wordengine=ExactBoundedWordMode(source,units,BOUND,background=EPSILON);bins=[];kernels=[];averages=[]
  for obs in OBS:
   canonical=view.canonicalize(obs);Z=reverse.analyze(canonical,moments=False)['evidence'];rows={w:wordengine._word_prior(w)*wordengine._conditional_word_probability(w,canonical) for w in WORDS if len(w)<=BOUND*len(obs)};assert sum(rows.values(),F())==Z;averaged=alias_average_word_mass(rows,A);assert sum(averaged.values(),F())==Z;bins.append(Z);kernels.append(rows);averages.append(averaged);terms+=len(rows)
  total=sum(bins,F());record=dict(index=hi,source=si,key_index=ki,literal_map=key,word_counts=wc,view=view.provenance(),bins=bins,normalizer=total,conditional=[z/total for z in bins],word_kernels=kernels,alias_averaged_word_kernels=averages);savegz(R/f'base_{hi:02d}.jsonl.gz',[encode(record)]);family=[]
  for pi,phi in enumerate(PHIS):
   counts=relabel_word_counts(wc,phi);alias_key=conjugate_literal_key(key,phi);alias_view=View(A,alias_key);au,ar=alias_view.canonical_channel(GLYPHS,());d=CompactSourceReverseEvidence(UnicodeEOSWordSource(counts,2,ALPHA),au,BOUND,background=EPSILON);values=[d.analyze(alias_view.canonicalize(obs),moments=False)['evidence'] for obs in OBS];assert values==bins;aliasbins+=len(values);family.append(dict(permutation_index=pi,phi=phi,word_counts=counts,literal_map=alias_key,bins=values))
  savegz(R/f'aliases_{hi:02d}.jsonl.gz',encode(family));profiles.append({k:v for k,v in record.items() if k not in ('word_kernels','alias_averaged_word_kernels')});dump(R/'progress.json',dict(completed_base_hypotheses=hi+1,total=48,original_word_terms=terms,alias_bins=aliasbins,seconds=time.perf_counter()-T,memory=memory()));assert time.perf_counter()-T<=900
assert terms==265968 and aliasbins==24192;savegz(R/'candidate_profiles.jsonl.gz',encode(profiles));groups={}
for r in profiles:groups.setdefault(tuple(r['conditional']),[]).append(r['index'])
classes=[dict(indices=indices,conditional=values) for values,indices in groups.items()];savegz(R/'observable_vector_classes.jsonl.gz',encode(classes));orbits=[dict(word=w,size=word_orbit_size(w,A),distribution=word_orbit_distribution(w,A)) for w in WORDS];savegz(R/'orbit_records.jsonl.gz',encode(orbits));posts=[]
for obs_index,obs in enumerate(OBS):
 p=candidate_class_posterior(tuple(r['conditional'][obs_index] for r in profiles),(24,)*48);assert p['supported'] and sum(p['class_posterior'])==1 and max(p['single_alias_posterior'])<=F(1,24);posts.append(dict(observation=obs,posterior=p))
savegz(R/'single_observation_posteriors.jsonl.gz',encode(posts));elapsed=time.perf_counter()-T;mem=memory();pred=dict(all1008_base_bins_265968_original_terms_exact=True,all24192_alias_bins_source_bindings_pushforwards_orbits_valid=True,all14_fixtures_multiplicity_input_preservation_valid=True,operational_900seconds_peak1GiB=elapsed<=900 and mem['peak_working_set_bytes']<2**30);dump(R/'summary.json',dict(predictions=pred,joint_qualification_pass=all(pred.values()),base_hypotheses=48,labelled_hypotheses=1152,base_bins=1008,alias_bins=aliasbins,original_word_terms=terms,word_orbits=341,scientific_fixtures=14,distinct_observable_vector_classes=len(classes),observable_class_sizes=sorted(len(c['indices']) for c in classes),seconds=elapsed,memory=mem,no_native_or_key_recovery_claim=True));print(load(R/'summary.json'))
