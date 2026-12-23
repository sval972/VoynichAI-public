"""Exhaustive vocabulary support scan independent of production signature filters."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
import random,sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_E267_conditional_historical_channel import fit_counter,oracle_model
from tools.E267_control_spec import toy_training
from tools.E268_control_spec import encode

PRIORS=('FREQUENCY','UNIFORM');SENTINEL='\U0010fffd'


def word_priors(counts):
    denom=F(sum(counts.values()))+F(len(counts),2)
    return {'FREQUENCY':{w:(n+F(1,2))/denom for w,n in counts.items()},'UNIFORM':{w:F(1,len(counts)) for w in counts}}


def signature(word,choices):
    lengths=[set() for _ in range(len(word)+1)];lengths[0]={0};last=set();alphabet=set()
    for i in range(len(word)):
        for event,p in choices(word[i:],'START' if not i else 'INNER'):
            assert p>0
            j=i+len(event[1]);lengths[j].update(n+len(event[2]) for n in lengths[i]);alphabet.update(event[2])
            if j==len(word):last.add(event[2][-1])
    first={e[2][0] for e,p in choices(word,'START')}
    return dict(first=tuple(sorted(first)),last=tuple(sorted(last)),lengths=tuple(sorted(lengths[-1]))),alphabet


def support(surface,word,choices):
    # Every vocabulary word is scanned, without using any signature pruning.
    @lru_cache(None)
    def can(i,j):
        if i==len(word):return j==len(surface)
        for e,p in choices(word[i:],'START' if not i else 'INNER'):
            if surface[j:j+len(e[2])]==e[2] and can(i+len(e[1]),j+len(e[2])):return True
        return False
    return can(0,0)


def assemble(surface,prior,wordcounts,priors,likelihoods,signatures):
    attempted=sum(bool(surface) and surface[0] in s['first'] and surface[-1] in s['last'] and len(surface) in s['lengths'] for s in signatures.values())
    masses={w:priors[prior][w]*p for w,p in likelihoods.items()};z=sum(masses.values(),F())
    ordered=sorted(masses,key=lambda w:(-masses[w],w));mode=ordered[0] if ordered else None;lengths=defaultdict(F)
    for w,p in masses.items():lengths[len(w)]+=p
    return dict(prior=prior,vocabulary_size=len(wordcounts),signature_candidates=attempted,positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if mode is not None else None,length_posterior={n:p/z for n,p in sorted(lengths.items())} if z else {},candidates=[dict(canonical=w,channel_probability=likelihoods[w],source_prior=priors[prior][w],joint_mass=masses[w],posterior=masses[w]/z) for w in sorted(masses)])


def independently_summarize(records):
    metrics={}
    for prior in PRIORS:
        original=[r for r in records if r['prior']==prior and r['kind']=='ORIGINAL'];changed=[r for r in records if r['prior']==prior and r['kind']=='ORDER_PERTURBED'];sent=[r for r in records if r['prior']==prior and r['kind']=='SENTINEL']
        confident=lambda r:r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100)
        metrics[prior]=dict(original_cases=len(original),original_exact=sum(r['truth']['exact_mode'] for r in original),original_supported=sum(r['analysis']['supported'] for r in original),truth_absent_vocabulary=sum(not r['truth']['in_training_vocabulary'] for r in original),truth_not_positive_candidate=sum(not r['truth']['positive_candidate'] for r in original),original_wrong_with_posterior_ge_99pct=sum(confident(r) and not r['truth']['exact_mode'] for r in original),original_true_posterior_mean=sum((F(*r['truth']['posterior']) for r in original),F())/len(original),perturbed_supported=sum(r['analysis']['supported'] for r in changed),perturbed_posterior_ge_99pct=sum(confident(r) for r in changed),perturbed_identical_cases=sum(r['identical_to_original'] for r in changed),perturbed_changed_supported=sum(r['analysis']['supported'] and not r['identical_to_original'] for r in changed),perturbed_changed_posterior_ge_99pct=sum(confident(r) and not r['identical_to_original'] for r in changed),sentinel_supported=sum(r['analysis']['supported'] for r in sent))
    pred=dict(frequency_original_exact_at_least_80=metrics['FREQUENCY']['original_exact']>=80,frequency_exact_strictly_exceeds_uniform=metrics['FREQUENCY']['original_exact']>metrics['UNIFORM']['original_exact'],both_priors_refuse_all_sentinels=all(r['sentinel_supported']==0 for r in metrics.values()))
    return encode(dict(prior_metrics=metrics,predictions=pred,joint_descriptive_pass=all(pred.values()),inverse_records=len(records),conditional_known_learned_channel_and_closed_source_vocabulary=True,no_target_text_or_length_input=True,no_native_or_confidence_calibration_claim=True))


if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E268/v1');reg=load('data/metadata/E268_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_closed_vocabulary_channel_decoder'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 26 tests' in q.stderr,(q.stdout,q.stderr)
    toy=toy_training();counts=Counter(r['dipl'] for r in toy);pooled,contexts=fit_counter(toy);probability,choices,m=oracle_model(pooled,contexts,'FULL_POSITION');priors=word_priors(counts);signatures={w:signature(w,choices)[0] for w in counts};expected=[]
    for prior in PRIORS:
        total=F()
        for size in range(4):
            for seq in product('abxyz',repeat=size):
                raw=''.join(seq);likelihoods={w:probability(raw,w) for w in counts if probability(raw,w)};a=assemble(raw,prior,counts,priors,likelihoods,signatures);total+=a['evidence'];expected.append(encode(dict(surface=raw,prior=prior,analysis=a)))
        assert total==1
    assert expected==readgz(o/'sourcefree_inverse_records.jsonl.gz') and len(expected)==312
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');decisions=readgz('results/E267/v1/source_decisions.jsonl.gz');targets=[]
    for held in range(5):
        candidates=[i for i,d in enumerate(decisions) if d['eligible'] and d['fold']==held and source[i]['spans']]
        digests={i:sha256(('E268-held-pilot-v1\0'+source[i]['record_id']).encode('utf-8')).hexdigest() for i in candidates};assert len(set(digests.values()))==len(digests)
        for i in sorted(candidates,key=lambda i:(digests[i],i))[:20]:targets.append(dict(source_index=i,fold=held,selection_sha256=digests[i],original_reference=source[i]))
    assert targets==readgz(o/'selected_targets.jsonl.gz') and len(targets)==100
    models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];compiled=readgz(o/'compiled_models.jsonl.gz');stored=readgz(o/'inverse_records.jsonl.gz');expectedrows=[];scan_checks=positive_checks=signature_checks=word_count_checks=0
    for modelrecord in models:
        held=modelrecord['fold'];indices=modelrecord['fitting_source_indices'];assert all(decisions[i]['eligible'] and decisions[i]['fold']!=held for i in indices)
        counts=Counter(source[i]['dipl'] for i in indices);priors=word_priors(counts);pooled,contexts=fit_counter(source[i] for i in indices);probability,choices,m=oracle_model(pooled,contexts,'FULL_POSITION');assert m==modelrecord['model']
        signatures={};alphabet=set();words=[]
        for w in sorted(counts):
            sig,letters=signature(w,choices);signatures[w]=sig;alphabet.update(letters);signature_checks+=1;word_count_checks+=1;words.append(dict(canonical=w,count=counts[w],priors={p:priors[p][w] for p in PRIORS},signature=sig))
        assert SENTINEL not in alphabet
        assert encode(dict(fold=held,reused_E267_variant='FULL_POSITION',training_word_occurrences=sum(counts.values()),vocabulary_size=len(counts),output_alphabet=sorted(alphabet),words=words))==compiled[held]
        for targetindex,target in enumerate(targets):
            if target['fold']!=held:continue
            raw=target['original_reference']['facs'];rid=target['original_reference']['record_id'];seed=sha256(('E268-order-perturb-v1\0'+rid).encode('utf-8')).hexdigest();rng=random.Random(int(seed,16));permutation=list(range(len(raw)))
            for i in range(len(permutation)-1,0,-1):j=rng.randrange(i+1);permutation[i],permutation[j]=permutation[j],permutation[i]
            altered=''.join(raw[i] for i in permutation);assert Counter(altered)==Counter(raw)
            queries=[dict(kind='ORIGINAL',surface=raw),dict(kind='ORDER_PERTURBED',surface=altered,original_indices=permutation,seed_sha256=seed,identical_to_original=altered==raw),dict(kind='SENTINEL',surface=raw+SENTINEL)]
            for query in queries:
                likelihoods={}
                if query['kind']!='SENTINEL':
                    for w in sorted(counts):
                        supported=support(query['surface'],w,choices);scan_checks+=1
                        if supported:p=probability(query['surface'],w);assert p>0;likelihoods[w]=p;positive_checks+=1
                for prior in PRIORS:
                    a=assemble(query['surface'],prior,counts,priors,likelihoods,signatures);truth=None
                    if query['kind']=='ORIGINAL':
                        trueword=target['original_reference']['dipl'];poster={c['canonical']:c['posterior'] for c in a['candidates']};truth=dict(in_training_vocabulary=trueword in counts,positive_candidate=trueword in poster,exact_mode=a['mode']==trueword,posterior=poster.get(trueword,F()))
                    expectedrows.append(encode(dict(target_index=targetindex,fold=held,**query,prior=prior,analysis=a,truth=truth)))
            dump(o/'audit_progress.json',dict(fold=held,inverse_records=len(expectedrows),exhaustive_word_support_scans=scan_checks,seconds=time.perf_counter()-begin));print(load(o/'audit_progress.json'),flush=True)
            if time.perf_counter()-begin>1800:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,inverse_records=len(expectedrows)));sys.exit(2)
    assert expectedrows==stored and len(expectedrows)==600
    assert independently_summarize(expectedrows)==load(o/'summary.json')
    prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=26,sourcefree_inverse_queries=312,selected_original_targets=100,inverse_records=600,independent_training_word_counts=word_count_checks,exact_word_signatures=signature_checks,exhaustive_unpruned_word_support_scans=scan_checks,positive_word_likelihood_checks=positive_checks,all_priors_evidence_full_text_posteriors_lengths_modes_truths_and_predictions_exact=True,no_target_text_or_length_input=True,known_learned_channel_and_closed_source_vocabulary=True,no_native_or_confidence_calibration_claim=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
