from pathlib import Path
from fractions import Fraction as F
from math import log2
import sys,time,gc,shutil,numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz as original_savegz
from tools.E269_control_spec import encode
from tools.E283_control_spec import decision,summarize
from tools.E282_process_memory import memory
from src.statistics.shared_lexicon_wildcard import SharedLexiconWildcard
from src.statistics.latent_abbreviation_channel import LatentSupportError
T=time.perf_counter();O=Path('results/E283/v2');amend=load('data/metadata/E283_evaluation_resume_registration.json')
for p,h in amend['frozen_inputs'].items():assert sha(p)==h
assert sha(__file__)==amend['resume_code_sha256']
assert not O.exists();O.mkdir(parents=True)
fits=readgz('results/E283/v1/fitted_models.jsonl.gz');assert len(fits)==5
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz')
for name in ['fixtures.json','fit_completed_before_target_queries.json']:shutil.copyfile(Path('results/E283/v1')/name,O/name)
def prior(lex):return [(r['word'],F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']]
def savegz(path,rows):original_savegz(path,encode(rows))
# Only fold/raw/index metadata is passed into inverse scoring; old candidates ignored.
oldobs=readgz('results/E272/v1/observation_vectors.jsonl.gz');queries=[dict(observation_index=o['observation_index'],fold=o['fold'],surface=o['surface']) for o in oldobs];del oldobs
dump(O/'evaluation_queries.json',queries);vectors=[];cache={}
try:
    for lex,fit in zip(lexicons,fits):
        fold=lex['fold'];graph=SharedLexiconWildcard(prior(lex),lex['marker_units'],8,300000,3000000)
        for query in [q for q in queries if q['fold']==fold]:
            if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute producer phase cap')
            analyses={}
            for label,theta in [('UNIFORM',[0.]*len(graph.markers)),('LATENT',fit['fit']['theta'])]:
                try:stats=graph.observation_statistics(query['surface'],None,theta)
                except LatentSupportError:
                    g=graph.compile(query['surface']);assert len(g['terminal_states'])==0
                    stats=dict(evidence=0.,posterior={},mask_counts={},chosen=[0.]*len(graph.markers),conditional_probabilities={},root_backward_evidence=0.,states=len(g['states']),edges=len(g['edges']))
                analyses[label]=dict(**decision(stats),statistics=stats)
            vector=dict(**query,status='COMPLETE',analyses=analyses);vectors.append(vector);cache[query['observation_index']]=vector
            if len(vectors)%25==0:savegz(O/'observation_progress.jsonl.gz',vectors);print(dict(evaluation_queries=len(vectors),seconds=time.perf_counter()-T),flush=True)
        del graph;gc.collect()
except Exception as e:savegz(O/'incomplete_observations.jsonl.gz',vectors);dump(O/'incomplete.json',dict(phase='EVALUATION',reason=repr(e),observations=len(vectors),gates_not_scored=True,seconds=time.perf_counter()-T));raise
assert len(vectors)==427;savegz(O/'observation_vectors.jsonl.gz',vectors)
# Answer fields enter only assessment after all probability vectors are saved.
oldcases=readgz('results/E272/v1/case_records.jsonl.gz');cases=[]
for old in oldcases:
    reference=old['original_reference'];truth=reference['dipl'];rawprob=F(*old['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10']['comparison']['RAW_probability']);answers={}
    for label,a in cache[old['observation_index']]['analyses'].items():
        posterior=a['statistics']['posterior'];answers[label]=dict(**{k:v for k,v in a.items() if k!='statistics'},truth=dict(positive_candidate=truth in posterior,exact_mode=truth==a['mode'],posterior=posterior.get(truth,0.)))
    cases.append(encode(dict(target_index=old['target_index'],source_index=old['source_index'],fold=old['fold'],observation_index=old['observation_index'],original_reference=reference,changed=old['changed'],status='COMPLETE',analyses=answers,RAW_probability=rawprob,RAW_probability_positive=bool(rawprob),RAW_probability_float=float(rawprob))))
savegz(O/'case_records.jsonl.gz',cases);s=summarize(cases,fits,len(vectors));s.update(training_occurrences=500,training_groups=400,seconds=time.perf_counter()-T,memory=memory(),NumPy_version=np.__version__);dump(O/'summary.json',s);print(s['predictions'])
