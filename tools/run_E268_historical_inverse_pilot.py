from pathlib import Path
from collections import Counter
from itertools import product
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.closed_vocabulary_channel_decoder import ClosedVocabularyChannelDecoder as Decoder
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Channel
from tools.E267_control_spec import toy_training
from tools.E268_control_spec import PRIORS,SENTINEL,restore_channel,select_targets,observations,encode,summary

o=Path('results/E268/v1');reg=load('data/metadata/E268_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();toyrows=toy_training();toy=Decoder(Channel('FULL_POSITION').fit(toyrows),Counter(r['dipl'] for r in toyrows));toyrecords=[]
for prior in PRIORS:
    total=F()
    for size in range(4):
        for seq in product('abxyz',repeat=size):
            surface=''.join(seq);r=toy.analyze(surface,prior);allmass=sum((toy.priors[prior][w]*toy.word_likelihood(surface,w) for w in toy.words),F());assert allmass==r['evidence'];total+=allmass;toyrecords.append(encode(dict(surface=surface,prior=prior,analysis=r)))
    assert total==1
assert len(toyrecords)==312;savegz(o/'sourcefree_inverse_records.jsonl.gz',toyrecords)
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');decisions=readgz('results/E267/v1/source_decisions.jsonl.gz');targets=select_targets(source,decisions);assert len(targets)==100;savegz(o/'selected_targets.jsonl.gz',targets)
oldmodels=readgz('results/E267/v1/fold_models.jsonl.gz');models=[r for r in oldmodels if r['variant']=='FULL_POSITION'];assert len(models)==5
compiled=[];out=[]
for modelrecord in models:
    held=modelrecord['fold'];channel=restore_channel(modelrecord);counts=Counter(source[i]['dipl'] for i in modelrecord['fitting_source_indices']);decoder=Decoder(channel,counts);assert SENTINEL not in decoder.output_alphabet
    compiled.append(encode(dict(fold=held,reused_E267_variant='FULL_POSITION',training_word_occurrences=sum(counts.values()),vocabulary_size=len(counts),output_alphabet=sorted(decoder.output_alphabet),words=[dict(canonical=w,count=counts[w],priors={p:decoder.priors[p][w] for p in PRIORS},signature=decoder.signatures[w]) for w in decoder.words])))
    for targetindex,target in enumerate(targets):
        if target['fold']!=held:continue
        for query in observations(target):
            for prior in PRIORS:
                result=decoder.analyze(query['surface'],prior);truth=None
                if query['kind']=='ORIGINAL':
                    text=target['original_reference']['dipl'];prob={r['canonical']:r['posterior'] for r in result['candidates']};truth=dict(in_training_vocabulary=text in counts,positive_candidate=text in prob,exact_mode=result['mode']==text,posterior=prob.get(text,F()))
                out.append(encode(dict(target_index=targetindex,fold=held,**query,prior=prior,analysis=result,truth=truth)))
        if len(out)%60==0:
            dump(o/'progress.json',dict(fold=held,inverse_records=len(out),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
            if time.perf_counter()-begin>1800:savegz(o/'incomplete_inverse_records.jsonl.gz',out);dump(o/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
    savegz(o/'compiled_model_signatures_progress.jsonl.gz',compiled)
assert len(out)==600;savegz(o/'compiled_models.jsonl.gz',compiled);savegz(o/'inverse_records.jsonl.gz',out);dump(o/'summary.json',summary(out));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin,python_version=sys.version));print(load(o/'summary.json'))
