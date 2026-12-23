from pathlib import Path
from fractions import Fraction as F
import sys,time,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E327_control_spec import *
from tools.research_checkpoint_helpers import check_guard
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence
from src.statistics.literal_map_output_view import LiteralMapOutputView
T=time.perf_counter();reg=load('data/metadata/E327_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];check_guard('E326_independent_composite_refusal_v1')
R=Path('results/E327/v1');assert not R.exists();R.mkdir(parents=True)
for wc in SOURCES:
    for phi in PHIS:assert SOURCE_OUTSIDE!={''.join(phi[c] for c in w):v for w,v in wc.items()}
candidates=readgz('results/E324/v1/candidate_profiles.jsonl.gz');inside=[tuple(F(*p) for p in r['conditional']) for r in candidates]
outside=[];worlds=[];answers=[]
def add_worlds(rows,kind,seeds):
    for hi,row in enumerate(rows):
        for base in seeds:
            world=f'W{len(worlds):03d}';seed=100000*hi+base
            worlds.append(dict(world=world,outputs=sample(row,seed)))
            answers.append(dict(world=world,kind=kind,profile_index=hi,seed=seed,true_candidate_class=hi if kind=='in_family' else None))
add_worlds(inside,'in_family',IN_SEEDS)
for oi,spec in enumerate(OUTSIDE):
    group=[]
    for ki,key in enumerate(KEYS):
        view=LiteralMapOutputView(A,key);units,rules=view.canonical_channel(GLYPHS,())
        source=UnicodeEOSWordSource(spec['word_counts'],2,ALPHA)
        decoder=CompactSourceReverseEvidence(source,units,BOUND,background=spec['epsilon'])
        bins=[decoder.analyze(view.canonicalize(obs),moments=False)['evidence'] for obs in OBS];normalizer=sum(bins,F());row=tuple(p/normalizer for p in bins)
        assert min(row)>0 and sum(row,F())==1
        record=dict(index=24*oi+ki,kind=spec['kind'],key_index=ki,word_counts=spec['word_counts'],literal_map=key,epsilon=spec['epsilon'],view=view.provenance(),bins=bins,normalizer=normalizer,conditional=row,candidate_vector_matches=[i for i,p in enumerate(inside) if p==row])
        outside.append(record);group.append(row);savegz(R/f'outside_profile_{24*oi+ki:02d}.jsonl.gz',encode([record]))
        dump(R/'generator_progress.json',dict(outside_profiles=len(outside),worlds=len(worlds),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
    add_worlds(group,spec['kind'],spec['seeds'])
assert len(worlds)==len(answers)==192
dump(R/'blind_outputs.json',worlds);dump(R/'answers.json',answers)
savegz(R/'outside_profiles.jsonl.gz',encode(outside))
groups={}
for r in outside:groups.setdefault(tuple(r['conditional']),[]).append(r['index'])
savegz(R/'outside_equality_groups.jsonl.gz',encode([dict(indices=indices,conditional=row) for row,indices in groups.items()]))
elapsed=time.perf_counter()-T;mem=memory();dump(R/'generator_binding.json',dict(registration_sha256=sha('data/metadata/E327_preregistration.json'),blind_sha256=sha(R/'blind_outputs.json'),answers_sha256=sha(R/'answers.json'),profiles_sha256=sha(R/'outside_profiles.jsonl.gz'),worlds=192,draws=98304,outside_profiles=48,distinct_outside_vectors=len(groups),outside_candidate_vector_matches=sum(bool(r['candidate_vector_matches']) for r in outside),formal_source_outside_all24_relabellings=True,seconds=elapsed,memory=mem,operational=elapsed<=900 and mem['peak_working_set_bytes']<2**30));print('192 supported-output worlds generated; answers separate')
