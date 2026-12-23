from pathlib import Path
from fractions import Fraction as F
from math import lcm
from random import Random
import sys,time,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E334_fresh_control_spec import *
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence
from src.statistics.literal_map_output_view import LiteralMapOutputView
T=time.perf_counter();reg=load('data/metadata/E334_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E334/v1');assert not R.exists();R.mkdir(parents=True)
assert all(NEW_SOURCE!={''.join(phi[c] for c in w):n for w,n in wc.items()} for wc in SOURCES for phi in PHIS)
inside=[tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz')];outside=[];support=True
for oi,spec in enumerate(OUTSIDE):
 for ki,key in enumerate(KEYS):
  view=LiteralMapOutputView(A,key);units,_=view.canonical_channel(GLYPHS,());reverse=CompactSourceReverseEvidence(UnicodeEOSWordSource(spec['word_counts'],2,ALPHA),units,BOUND,background=spec['epsilon']);bins=[reverse.analyze(view.canonicalize(obs),moments=False)['evidence'] for obs in OBS];normalizer=sum(bins,F());row=tuple(p/normalizer for p in bins);matches=[i for i,p in enumerate(inside) if p==row];ready=min(row)>0 and sum(row,F())==1 and not matches;support=support and ready
  outside.append(dict(index=24*oi+ki,kind=spec['kind'],key_index=ki,word_counts=spec['word_counts'],literal_map=key,epsilon=spec['epsilon'],bins=bins,normalizer=normalizer,conditional=row,candidate_vector_matches=matches));dump(R/'generator_progress.json',dict(profiles=len(outside),support_ready_so_far=support,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
savegz(R/'outside_profiles.jsonl.gz',encode(outside));equality={}
for r in outside:equality.setdefault(tuple(r['conditional']),[]).append(r['index'])
savegz(R/'outside_equality_groups.jsonl.gz',encode([dict(indices=ids,conditional=row) for row,ids in equality.items()]));worlds=[];answers=[];allseeds=set();oldseeds={r['seed'] for p in ('results/E325/v1/answers.json','results/E327/v1/answers.json') for r in load(p)}
def add(rows,kind,seeds):
 for hi,row in enumerate(rows):
  D=lcm(*(p.denominator for p in row));weights=[p.numerator*(D//p.denominator) for p in row];assert sum(weights)==D
  for base in seeds:
   seed=100000*hi+base;assert seed not in oldseeds and seed not in allseeds;allseeds.add(seed);rng=Random(seed);outputs=[]
   for _ in range(N):
    v=rng.randrange(D)
    for i,w in enumerate(weights):
     if v<w:outputs.append(OBS[i]);break
     v-=w
   name=f'W{len(worlds):03d}';worlds.append(dict(world=name,outputs=outputs));answers.append(dict(world=name,kind=kind,profile_index=hi,seed=seed,true_candidate_class=hi if kind=='in_family' else None))
if support:
 add(inside,'in_family',IN_SEEDS)
 for oi,spec in enumerate(OUTSIDE):add([r['conditional'] for r in outside[24*oi:24*(oi+1)]],spec['kind'],spec['seeds'])
 assert len(worlds)==240 and len(allseeds)==240;dump(R/'blind_outputs.json',worlds);dump(R/'answers.json',answers)
elapsed=time.perf_counter()-T;mem=memory();dump(R/'generator_binding.json',dict(status='pass' if support else 'support_fail',support_ready=support,registration_sha256=sha('data/metadata/E334_preregistration.json'),outside_profiles=72,distinct_outside_vectors=len(equality),outside_null_vector_matches=sum(bool(r['candidate_vector_matches']) for r in outside),worlds=len(worlds),draws=N*len(worlds),new_unique_seeds=len(allseeds),no_old_E325_E327_seed_reuse=True,hashes={p:sha(R/p) for p in ('outside_profiles.jsonl.gz',)+(('blind_outputs.json','answers.json') if support else ())},seconds=elapsed,memory=mem,operational=elapsed<=900 and mem['peak_working_set_bytes']<2**30));print(dict(status='pass' if support else 'support_fail',worlds=len(worlds),outside_profiles=72))
