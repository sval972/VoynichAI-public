from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E269_control_spec import PRIORS,encode,summarize
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.open_vocabulary_channel_decoder import OpenVocabularyChannelDecoder as Decoder,InverseResourceLimit
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Channel
from tools.E267_control_spec import toy_training
from tools.E268_control_spec import restore_channel

o=Path('results/E269/v1');reg=load('data/metadata/E269_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();toy=toy_training();d=Decoder(Channel('FULL_POSITION').fit(toy),Counter(r['dipl'] for r in toy));toyrecords=[];brute_pairs=0
for size in range(4):
    for rawseq in product('abxyz',repeat=size):
        raw=''.join(rawseq);likelihoods={}
        for length in range(2*size+1):
            for seq in product('ab',repeat=length):
                canonical=''.join(seq);p=d.channel.probability(raw,canonical);brute_pairs+=1
                if p:likelihoods[canonical]=p
        assert set(likelihoods)==set(d.canonical_preimages(raw)[0])
        for prior in PRIORS:
            a=d.analyze(raw,prior);assert a['evidence']==sum((p*d.source_probability(w,prior) for w,p in likelihoods.items()),F());toyrecords.append(encode(dict(surface=raw,prior=prior,analysis=a)))
assert brute_pairs==16686 and len(toyrecords)==312;savegz(o/'sourcefree_inverse_records.jsonl.gz',toyrecords)
source_mass=[]
for prior in PRIORS:
    mass=sum((d.source_probability(''.join(s),prior) for n in range(7) for s in product('ab',repeat=n)),F())
    survival=sum((d.source.prefix_probability(''.join(s)) for s in product('ab',repeat=7)),F())*(F(1) if prior=='OPEN_M2' else F(1,10));assert mass+survival==1
    source_mass.append(encode(dict(prior=prior,complete_word_cases=127,surviving_prefix_cases=128,complete_mass=mass,surviving_mass=survival,total_mass=mass+survival)))
dump(o/'sourcefree_source_mass.json',source_mass)
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');targets=readgz('results/E268/v1/selected_targets.jsonl.gz');queries=[r for r in readgz('results/E268/v1/inverse_records.jsonl.gz') if r['prior']=='FREQUENCY'];assert len(queries)==300
models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];newmodels=[];out=[]
try:
    for modelrecord in models:
        held=modelrecord['fold'];counts=Counter(source[i]['dipl'] for i in modelrecord['fitting_source_indices']);d=Decoder(restore_channel(modelrecord),counts);newmodels.append(encode(dict(fold=held,training_word_occurrences=sum(counts.values()),vocabulary_size=len(counts),source=d.source.model_counts())))
        for qi,query in enumerate(queries):
            if query['fold']!=held:continue
            base={k:v for k,v in query.items() if k not in ('analysis','truth','prior')}
            for prior in PRIORS:
                a=d.analyze(query['surface'],prior);truth=None
                if query['kind']=='ORIGINAL':
                    text=targets[query['target_index']]['original_reference']['dipl'];ps={r['canonical']:r['posterior'] for r in a['candidates']};truth=dict(in_training_vocabulary=text in counts,positive_candidate=text in ps,outside_source_alphabet=any(c not in d.source.alphabet_set for c in text),exact_mode=a['mode']==text,posterior=ps.get(text,F()))
                out.append(encode(dict(**base,prior=prior,analysis=a,truth=truth)))
            if len(out)%20==0:
                dump(o/'progress.json',dict(fold=held,inverse_records=len(out),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
                if time.perf_counter()-begin>1800:raise InverseResourceLimit('phase time cap')
except InverseResourceLimit as e:
    savegz(o/'incomplete_inverse_records.jsonl.gz',out);dump(o/'incomplete.json',dict(gates_not_scored=True,reason=str(e),fold=held,query_index=qi,seconds=time.perf_counter()-begin));raise
assert len(out)==600;savegz(o/'canonical_source_models.jsonl.gz',newmodels);savegz(o/'inverse_records.jsonl.gz',out);dump(o/'summary.json',summarize(out,load('results/E268/v1/summary.json')));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(load(o/'summary.json')['predictions'])
