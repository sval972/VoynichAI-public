"""Independent selection, DFS, old/new channels, EOS sources and case metrics."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E269_control_spec import encode
from tools.verify_E269_open_historical_inverse import source_oracle,dfs_preimages
from tools.verify_E267_conditional_historical_channel import fit_counter,oracle_model
from tools.verify_E271_opportunity_channel_v2 import oracle
from tools.verify_E270_historical_surface_density import comparison,metrics
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
CHANNELS=('OLD_POSITION','OPPORTUNITY_POSITION');PRIORS=('OPEN_M2','LEX90_M2_10')

def summarize(rows,expected=500):
    done=[r for r in rows if r['status']=='COMPLETE'];unresolved=len(rows)-len(done);complete=len(done)==expected and len(rows)==expected;groups={}
    for c in CHANNELS:
        groups[c]={}
        for p in PRIORS:
            groups[c][p]={}
            for scope in ('ALL','CHANGED','UNCHANGED'):
                chosen=[r for r in done if scope=='ALL' or (scope=='CHANGED' and r['changed']) or (scope=='UNCHANGED' and not r['changed'])];analyses=[r['analyses'][c+'/'+p] for r in chosen];finite=[dict(original_reference=r['original_reference'],comparison=r['analyses'][c+'/'+p]['comparison']) for r in chosen if r['analyses'][c+'/'+p]['comparison']['comparison_status']=='FINITE']
                groups[c][p][scope]=dict(records=len(chosen),exact=sum(a['truth']['exact_mode'] for a in analyses),supported=sum(a['supported'] for a in analyses),truth_not_positive=sum(not a['truth']['positive_candidate'] for a in analyses),truth_absent_training_vocabulary=sum(not a['truth']['in_training_vocabulary'] for a in analyses),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and F(*a['max_word_posterior'])>=F(99,100) for a in analyses),full_canonical_loss_infinite=any(not a['supported'] for a in analyses),full_RAW_loss_infinite=any(not F(*a['comparison']['RAW_probability']) for a in analyses),finite_comparison_records=len(finite),finite_canonical_metrics=metrics(finite,'canonical'),finite_RAW_metrics=metrics(finite,'RAW'))
    pos=groups['OPPORTUNITY_POSITION'];mix=pos['LEX90_M2_10'];recovery=mix['ALL']['exact']>=F(9,10)*expected and mix['CHANGED']['records']>0 and mix['CHANGED']['exact']>=F(85,100)*mix['CHANGED']['records'];better=all(pos[p]['ALL']['finite_comparison_records']==expected and groups['OLD_POSITION'][p]['ALL']['finite_comparison_records']==expected and all(pos[p]['ALL']['finite_canonical_metrics'][m]<groups['OLD_POSITION'][p]['ALL']['finite_canonical_metrics'][m] for m in ('bits_per_surface','equal_page_bits_per_surface')) for p in PRIORS)
    pred=dict(all_queries_completed=complete,opportunity_mixture_exact_overall90_and_changed85=recovery if complete else None,opportunity_density_beats_old_both_priors_all_supported=better if complete else None)
    return dict(expected_cases=expected,case_records=len(rows),completed_cases=len(done),unresolved_cases=unresolved,predictive_gates_scored=complete,completed_only_diagnostics=not complete,groups=groups,predictions=pred,joint_descriptive_pass=complete and all(pred.values()),same_previously_exposed_historical_source=True,no_native_or_calibrated_confidence_claim=True)

def case_analysis(raw,words,probability,prior,rawprior,label,trueword,wc):
    masses={w:probability(raw,w)*prior(w,label) for w in words};z=sum(masses.values(),F());mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None;lengths=Counter()
    for w,m in masses.items():lengths[len(w)]+=m
    return dict(positive_canonical_words=len(words),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if z else None,length_posterior={n:m/z for n,m in sorted(lengths.items())} if z else {},truth=dict(positive_candidate=trueword in masses,exact_mode=mode==trueword,posterior=masses.get(trueword,F())/z if z else F(),in_training_vocabulary=trueword in wc),comparison=comparison(z,rawprior(raw,label)))

if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E272/v1');reg=load('data/metadata/E272_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_E272_all_word_scope','tests.test_opportunity_abbreviation_channel','tests.test_open_vocabulary_channel_decoder','tests.test_surface_density_comparison'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 93 tests' in q.stderr,(q.stdout,q.stderr)
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');oldmodels=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];newmodels=readgz('results/E271/v1/fitted_models.jsonl.gz');canmodels=readgz('results/E269/v1/canonical_source_models.jsonl.gz');rawmodels=readgz('results/E270/v1/RAW_source_models.jsonl.gz');oldpilot={r['source_index'] for r in readgz('results/E268/v1/selected_targets.jsonl.gz')};targets=[]
    for mr in oldmodels:
        ranked=sorted(mr['target_source_indices'],key=lambda i:(sha256(b'E272-all-word-held-v1\x00'+source[i]['record_id'].encode('utf-8')).digest(),i))[:100]
        for index in ranked:targets.append(dict(target_index=len(targets),fold=mr['fold'],source_index=index,old_pilot_overlap=index in oldpilot,original_reference=source[index]))
    assert len(targets)==500 and targets==readgz(o/'selected_targets.jsonl.gz');stored=readgz(o/'case_records.jsonl.gz');vectors=readgz(o/'observation_vectors.jsonl.gz');out=[];visited_vectors=set();candidatechecks=contexts=limits=0
    for mr,nm in zip(oldmodels,newmodels):
        held=mr['fold'];wc=Counter(source[i]['dipl'] for i in mr['fitting_source_indices']);rwc=Counter(source[i]['facs'] for i in mr['fitting_source_indices']);prior,_,alphabet,sm=source_oracle(wc);rawprior,_,_,rm=source_oracle(rwc);assert encode(sm)==canmodels[held]['source'] and encode(rm)==rawmodels[held]['source'];contexts+=len(sm['contexts'])+len(rm['contexts']);counts,roles=fit_counter(source[i] for i in mr['fitting_source_indices']);oldP,_,om=oracle_model(counts,roles,'FULL_POSITION');assert om==mr['model'];newP=oracle(nm['model'],'OPPORTUNITY_POSITION')[1];channels={'OLD_POSITION':oldP,'OPPORTUNITY_POSITION':newP};markers=tuple(tuple(e) for e in om['markers'])
        for t in targets:
            if t['fold']!=held:continue
            saved=stored[t['target_index']];raw=t['original_reference']['facs'];base=dict(**t,changed=bool(t['original_reference']['spans']))
            try:words,prefixes=dfs_preimages(raw,alphabet,markers)
            except RuntimeError as e:
                assert saved['status']=='RESOURCE_LIMIT' and 'preimage cap' in saved['reason'];assert all(saved[k]==v for k,v in base.items());out.append(saved);limits+=1;continue
            assert saved['status']=='COMPLETE';oi=saved['observation_index'];obs=vectors[oi];assert obs['fold']==held and obs['surface']==raw and obs['observation_index']==oi and obs['prefix_states']==prefixes
            if oi not in visited_vectors:
                expected=[]
                for w in words:
                    ps={c:channels[c](raw,w) for c in CHANNELS};assert all(ps.values());expected.append(encode(dict(canonical=w,source_priors={p:prior(w,p) for p in PRIORS},channel_probabilities=ps)));candidatechecks+=2
                assert obs['candidates']==expected;visited_vectors.add(oi)
            analyses={}
            for c in CHANNELS:
                for p in PRIORS:analyses[c+'/'+p]=encode(case_analysis(raw,words,channels[c],prior,rawprior,p,t['original_reference']['dipl'],wc))
            out.append(dict(**base,status='COMPLETE',observation_index=oi,analyses=analyses))
        dump(o/'audit_progress.json',dict(fold=held,case_records=len(out),exact_channel_candidate_checks=candidatechecks,seconds=time.perf_counter()-begin));print(load(o/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>1800:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,cases=len(out)));sys.exit(2)
    assert len(out)==500 and out==stored and len(visited_vectors)==len(vectors);s=summarize(out);s['old_pilot_overlap_cases']=sum(t['old_pilot_overlap'] for t in targets);s['unique_completed_observations']=len(vectors);s['unique_candidate_vectors']=sum(len(r['candidates']) for r in vectors);assert s==load(o/'summary.json');assert load(o/'reused_models.json')==[dict(fold=f,canonical_source_matches_sealed=True,RAW_source_matches_sealed=True) for f in range(5)]
    previous=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=93,selected_all_word_cases=500,case_records=500,unique_completed_observations=len(vectors),exact_channel_candidate_checks=candidatechecks,independently_certified_resource_limited_cases=limits,independent_canonical_and_RAW_source_contexts=contexts,all_selection_DFS_preimages_sources_rational_channels_case_posteriors_modes_lengths_truths_RAW_comparisons_strata_and_predictions_verified=True,same_previously_exposed_historical_source=True,no_native_or_calibrated_confidence_claim=True,prior_unique_hash_checks=len(previous),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
