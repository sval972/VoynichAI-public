"""Independent Unicode source counters, DFS preimages, channel and posterior math."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E269_control_spec import encode,PRIORS
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_E267_conditional_historical_channel import fit_counter,oracle_model
from tools.E267_control_spec import toy_training


def source_oracle(wordcounts):
    alphabet=tuple(sorted(set(''.join(wordcounts))));rows=defaultdict(Counter);total=0
    for word,multiplicity in wordcounts.items():
        previous=(None,None)
        for token in (*word,None):rows[previous][token]+=multiplicity;total+=multiplicity;previous=(previous[1],token)
    def conditional(context,token):
        if token is not None and token not in alphabet:return F()
        row=rows.get(context,{})
        return F(10*row.get(token,0)+1,10*sum(row.values())+len(alphabet)+1)
    def prefix(word):
        p=F(1);context=(None,None)
        for c in word:
            if c not in alphabet:return F()
            p*=conditional(context,c);context=(context[1],c)
        return p
    def probability(word):
        return prefix(word)*conditional(((None,None)+tuple(word))[-2:],None) if all(c in alphabet for c in word) else F()
    lexical_den=F(sum(wordcounts.values()))+F(len(wordcounts),2)
    def prior(word,label):
        p=probability(word)
        if label=='OPEN_M2':return p
        return p/10+F(9,10)*(wordcounts[word]+F(1,2))/lexical_den if word in wordcounts else p/10
    ctxsort=lambda c:tuple('' if x is None else x for x in c)
    model=dict(order=2,alpha=F(1,10),alphabet=alphabet,total_training_events=total,EOS_lower_bound=F(1,10*total+len(alphabet)+1),contexts=[dict(context=context,counts=[dict(token=token,count=n) for token,n in sorted(row.items(),key=lambda kv:'' if kv[0] is None else kv[0])]) for context,row in sorted(rows.items(),key=lambda kv:ctxsort(kv[0]))])
    for ctx in rows:
        assert sum((conditional(ctx,c) for c in (*alphabet,None)),F())==1 and conditional(ctx,None)>=model['EOS_lower_bound']
    return prior,prefix,alphabet,model


def dfs_preimages(raw,alphabet,markers):
    visited=set();complete=set();pending=[(0,'')]
    while pending:
        i,prefix=pending.pop()
        if (i,prefix) in visited:continue
        visited.add((i,prefix))
        if i==len(raw):complete.add(prefix);continue
        if raw[i] in alphabet:pending.append((i+1,prefix+raw[i]))
        for e in markers:
            if raw[i:i+len(e[2])]==e[2] and all(c in alphabet for c in e[1]):pending.append((i+len(e[2]),prefix+e[1]))
        if len(visited)>150000 or len(complete)>100000:raise RuntimeError('independent preimage resource limit')
    return tuple(sorted(complete)),len(visited)


def assemble(raw,label,candidates,prefixes,channel_probability,prior):
    likelihoods={w:channel_probability(raw,w) for w in candidates};assert all(p>0 for p in likelihoods.values())
    source={w:prior(w,label) for w in candidates};masses={w:source[w]*p for w,p in likelihoods.items()};z=sum(masses.values(),F())
    mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None;lengths=defaultdict(F)
    for w,p in masses.items():lengths[len(w)]+=p
    return dict(prior=label,enumerated_prefix_states=prefixes,positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if mode is not None else None,length_posterior={n:p/z for n,p in sorted(lengths.items())} if z else {},candidates=[dict(canonical=w,channel_probability=likelihoods[w],source_prior=source[w],joint_mass=masses[w],posterior=masses[w]/z) for w in sorted(masses)])


def independently_summarize(records,old):
    metrics={}
    for prior in PRIORS:
        original=[r for r in records if r['prior']==prior and r['kind']=='ORIGINAL'];pert=[r for r in records if r['prior']==prior and r['kind']=='ORDER_PERTURBED'];sent=[r for r in records if r['prior']==prior and r['kind']=='SENTINEL']
        confident=lambda r:r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100)
        metrics[prior]=dict(original_cases=len(original),original_exact=sum(r['truth']['exact_mode'] for r in original),original_supported=sum(r['analysis']['supported'] for r in original),truth_absent_training_vocabulary=sum(not r['truth']['in_training_vocabulary'] for r in original),absent_vocabulary_truths_now_positive=sum(r['truth']['positive_candidate'] and not r['truth']['in_training_vocabulary'] for r in original),truth_not_positive_candidate=sum(not r['truth']['positive_candidate'] for r in original),source_alphabet_gap_truths=sum(r['truth']['outside_source_alphabet'] for r in original),original_wrong_with_posterior_ge_99pct=sum(confident(r) and not r['truth']['exact_mode'] for r in original),original_true_posterior_mean=sum(float(F(*r['truth']['posterior'])) for r in original)/len(original),perturbed_supported=sum(r['analysis']['supported'] for r in pert),perturbed_identical_cases=sum(r['identical_to_original'] for r in pert),perturbed_changed_supported=sum(r['analysis']['supported'] and not r['identical_to_original'] for r in pert),perturbed_changed_posterior_ge_99pct=sum(confident(r) and not r['identical_to_original'] for r in pert),sentinel_supported=sum(r['analysis']['supported'] for r in sent),maximum_positive_candidates=max(r['analysis']['positive_canonical_words'] for r in records if r['prior']==prior))
    old=old['prior_metrics']['FREQUENCY'];pred=dict(OPEN_positive_at_least_8_of_11_absent_truths=metrics['OPEN_M2']['absent_vocabulary_truths_now_positive']>=8,mixture_exact_at_least_old_87=metrics['LEX90_M2_10']['original_exact']>=87,mixture_wrong_ge99pct_no_more_than_old_1=metrics['LEX90_M2_10']['original_wrong_with_posterior_ge_99pct']<=1)
    return dict(prior_metrics=metrics,reused_E268_frequency_metrics=old,predictions=pred,joint_descriptive_pass=all(pred.values()),inverse_records=len(records),same_adaptive_pilot_as_E268=True,known_learned_channel_and_source_identity=True,no_target_text_length_or_membership_input=True,no_native_or_calibrated_confidence_claim=True)


if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E269/v1');reg=load('data/metadata/E269_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_open_vocabulary_channel_decoder'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 32 tests' in q.stderr,(q.stdout,q.stderr)
    toy=toy_training();wc=Counter(r['dipl'] for r in toy);pool,contexts=fit_counter(toy);channel,choices,m=oracle_model(pool,contexts,'FULL_POSITION');prior,prefix,alphabet,source_model=source_oracle(wc);markers=tuple(tuple(e) for e in m['markers']);toyrecords=[];brute=0;native_candidates=source_contexts=0
    for size in range(4):
        for seq in product('abxyz',repeat=size):
            raw=''.join(seq);allpositive=[]
            for length in range(2*size+1):
                for seq2 in product('ab',repeat=length):
                    word=''.join(seq2);p=channel(raw,word);brute+=1
                    if p:allpositive.append(word)
            candidates,prefixes=dfs_preimages(raw,alphabet,markers);assert set(candidates)==set(allpositive)
            for label in PRIORS:toyrecords.append(encode(dict(surface=raw,prior=label,analysis=assemble(raw,label,candidates,prefixes,channel,prior))))
    assert brute==16686 and toyrecords==readgz(o/'sourcefree_inverse_records.jsonl.gz') and len(toyrecords)==312
    mass_records=[]
    for label in PRIORS:
        mass=sum((prior(''.join(s),label) for n in range(7) for s in product('ab',repeat=n)),F());survival=sum((prefix(''.join(s)) for s in product('ab',repeat=7)),F())*(1 if label=='OPEN_M2' else F(1,10));assert mass+survival==1
        mass_records.append(encode(dict(prior=label,complete_word_cases=127,surviving_prefix_cases=128,complete_mass=mass,surviving_mass=survival,total_mass=mass+survival)))
    assert mass_records==load(o/'sourcefree_source_mass.json')
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');targets=readgz('results/E268/v1/selected_targets.jsonl.gz');queries=[r for r in readgz('results/E268/v1/inverse_records.jsonl.gz') if r['prior']=='FREQUENCY'];models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];newmodels=readgz(o/'canonical_source_models.jsonl.gz');out=[]
    for mr in models:
        held=mr['fold'];wc=Counter(source[i]['dipl'] for i in mr['fitting_source_indices']);prior,prefix,alphabet,sm=source_oracle(wc);source_contexts+=len(sm['contexts'])
        assert encode(dict(fold=held,training_word_occurrences=sum(wc.values()),vocabulary_size=len(wc),source=sm))==newmodels[held]
        pool,contexts=fit_counter(source[i] for i in mr['fitting_source_indices']);channel,choices,m=oracle_model(pool,contexts,'FULL_POSITION');assert m==mr['model'];markers=tuple(tuple(e) for e in m['markers']);maximum=max([1]+[len(e[1]) for e in markers])
        for qi,query in enumerate(queries):
            if query['fold']!=held:continue
            candidates,prefixes=dfs_preimages(query['surface'],alphabet,markers);native_candidates+=len(candidates);assert all(len(w)<=maximum*len(query['surface']) for w in candidates)
            base={k:v for k,v in query.items() if k not in ('analysis','truth','prior')}
            for label in PRIORS:
                a=assemble(query['surface'],label,candidates,prefixes,channel,prior);truth=None
                if query['kind']=='ORIGINAL':
                    word=targets[query['target_index']]['original_reference']['dipl'];ps={r['canonical']:r['posterior'] for r in a['candidates']};truth=dict(in_training_vocabulary=word in wc,positive_candidate=word in ps,outside_source_alphabet=any(c not in alphabet for c in word),exact_mode=a['mode']==word,posterior=ps.get(word,F()))
                out.append(encode(dict(**base,prior=label,analysis=a,truth=truth)))
            if len(out)%20==0:
                dump(o/'audit_progress.json',dict(fold=held,inverse_records=len(out),canonical_candidate_checks=native_candidates,seconds=time.perf_counter()-begin));print(load(o/'audit_progress.json'),flush=True)
                if time.perf_counter()-begin>1800:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,inverse_records=len(out)));sys.exit(2)
    assert out==readgz(o/'inverse_records.jsonl.gz') and len(out)==600
    assert independently_summarize(out,load('results/E268/v1/summary.json'))==load(o/'summary.json')
    previous=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=32,sourcefree_raw_canonical_brute_pairs=16686,sourcefree_inverse_queries=312,source_mass_records=2,source_mass_cases=510,reused_targets=100,new_inverse_records=600,independent_source_contexts=source_contexts,complete_historical_canonical_candidate_checks=native_candidates,all_source_counts_rows_DFS_preimages_channel_priors_evidence_posteriors_lengths_modes_truths_and_predictions_exact=True,proper_source_channel_composition_no_true_length_input=True,same_adaptive_pilot=True,no_native_or_calibrated_confidence_claim=True,prior_unique_hash_checks=len(previous),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
