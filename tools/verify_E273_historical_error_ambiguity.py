"""Separate sorted grouping and algebra, without the production pair module."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import groupby
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E269_control_spec import encode
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks

def sorted_pairs(source,indices):
    pairs=sorted((source[i]['facs'],source[i]['dipl'],i) for i in indices);table={};references={}
    for raw,group in groupby(pairs,key=lambda x:x[0]):
        table[raw]={};references[raw]={}
        for word,items in groupby(group,key=lambda x:x[1]):
            selected=list(items);table[raw][word]=len(selected);references[raw][word]=[x[2] for x in selected]
    return table,references

def oracle(table):
    total=sum(v for row in table.values() for v in row.values());maxima=sum(sorted(row.values())[-1] for row in table.values());collisions=[row for row in table.values() if len(row)>1]
    return dict(occurrences=total,raw_types=len(table),ambiguous_raw_types=len(collisions),ambiguous_occurrences=sum(v for row in collisions for v in row.values()),majority_oracle_correct=maxima,minimum_errors=total-maxima,word_only_oracle_bound=F(maxima,total),uses_true_labels_not_decoder=True)

def rows(table):return [dict(surface=raw,alternatives=[dict(canonical=w,count=n) for w,n in sorted(row.items())]) for raw,row in sorted(table.items())]

if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E273/v1');reg=load('data/metadata/E273_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_historical_pair_ambiguity','tests.test_E272_all_word_scope','tests.test_opportunity_abbreviation_channel','tests.test_open_vocabulary_channel_decoder','tests.test_surface_density_comparison'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 111 tests' in q.stderr,(q.stdout,q.stderr)
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];old=readgz('results/E272/v1/case_records.jsonl.gz');vectors=readgz('results/E272/v1/observation_vectors.jsonl.gz');eligible=sorted({i for mr in models for i in mr['target_source_indices']});assert len(eligible)==59158;full,refs=sorted_pairs(source,eligible);assert rows(full)==readgz(o/'full_corpus_pair_counts.jsonl.gz');collision=[dict(surface=raw,alternatives=[dict(canonical=w,count=n,source_indices=sorted(refs[raw][w])) for w,n in sorted(row.items())]) for raw,row in sorted(full.items()) if len(row)>1];assert collision==readgz(o/'full_corpus_collision_records.jsonl.gz');sample=defaultdict(Counter)
    for r in old:sample[(r['fold'],r['original_reference']['facs'])][r['original_reference']['dipl']]+=1
    out=[];tables=[];pairrows=ratios=0
    for mr in models:
        held=mr['fold'];table,_=sorted_pairs(source,mr['fitting_source_indices']);tables.append(dict(fold=held,raw_rows=rows(table)));pairrows+=sum(len(row) for row in table.values());alphabet={c for row in table.values() for word in row for c in word};markers=[tuple(e) for e in mr['model']['markers']]
        for case in old:
            if case['fold']!=held:continue
            r=case['original_reference'];raw=r['facs'];true=r['dipl'];seen=table.get(raw,{});n=sum(seen.values());ranked=sorted(seen,key=lambda w:(-seen[w],w));mode=ranked[0] if ranked else None;l=dict(supported=bool(n),mode=mode,empirical_choice_probability=F(seen[mode],n) if n else None,training_occurrences=n,training_alternatives=[dict(canonical=w,count=k) for w,k in sorted(seen.items())],exact_mode=mode==true);choices={x['canonical']:x for x in vectors[case['observation_index']]['candidates']};ds={}
            for key,a in case['analyses'].items():
                channel,prior=key.split('/');word=a['mode'];wrong=word!=true
                if not wrong:category='CORRECT'
                elif not a['supported']:category='SUPPORT_ZERO'
                elif not a['truth']['positive_candidate']:category='TRUE_OUTSIDE_CANDIDATES'
                else:category='COMPETING_TEXT_MODE'
                ratio=None
                if true in choices and word in choices:
                    cq=F(*choices[word]['channel_probabilities'][channel])/F(*choices[true]['channel_probabilities'][channel]);sp=F(*choices[word]['source_priors'][prior])/F(*choices[true]['source_priors'][prior]);ratio=dict(mode_to_true_channel=cq,mode_to_true_source_prior=sp,mode_to_true_joint=cq*sp);ratios+=1;assert cq*sp==F(*a['max_word_posterior'])/F(*a['truth']['posterior'])
                reason=None if a['truth']['positive_candidate'] else 'SOURCE_ALPHABET_GAP' if set(true)-alphabet else 'NO_CHANNEL_PREIMAGE';ds[key]=encode(dict(category=category,true_pair_training_count=seen.get(true,0),mode_pair_training_count=seen.get(word,0),training_raw_alternatives=len(seen),wrong_supported_seen_true_unseen_mode=wrong and a['supported'] and seen.get(true,0)>0 and seen.get(word,0)==0,ratios=ratio,absent_candidate_reason=reason))
            missing=[('MARKED',s['dipl']['text'],s['facs']['text']) for s in r['spans'] if ('MARKED',s['dipl']['text'],s['facs']['text']) not in markers];outside=sorted({c for chunk in r['outside_chunks'] for c in chunk}-alphabet);out.append(encode(dict(target_index=case['target_index'],fold=held,source_index=case['source_index'],original_reference=r,changed=case['changed'],RAW_LOOKUP=l,model_diagnostics=ds,source_annotation_missing_marked_actions=missing,source_annotation_outside_literal_alphabet=outside,annotated_path_known=not missing and not outside)))
        dump(o/'audit_progress.json',dict(fold=held,cases=len(out),seconds=time.perf_counter()-begin))
        if time.perf_counter()-begin>900:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,cases=len(out)));sys.exit(2)
    assert tables==readgz(o/'fold_pair_tables.jsonl.gz') and len(out)==500 and out==readgz(o/'diagnostic_records.jsonl.gz')
    groups={}
    for key in out[0]['model_diagnostics']:
        ds=[r['model_diagnostics'][key] for r in out];groups[key]=dict(category_counts=dict(sorted(Counter(d['category'] for d in ds).items())),wrong_supported_seen_true_unseen_mode=sum(d['wrong_supported_seen_true_unseen_mode'] for d in ds),true_pair_seen_cases=sum(d['true_pair_training_count']>0 for d in ds),training_raw_collision_cases=sum(d['training_raw_alternatives']>=2 for d in ds))
    ls=[r['RAW_LOOKUP'] for r in out];l=dict(cases=len(ls),supported=sum(x['supported'] for x in ls),abstentions=sum(not x['supported'] for x in ls),exact=sum(x['exact_mode'] for x in ls),wrong_supported=sum(x['supported'] and not x['exact_mode'] for x in ls));fo=oracle(full);so=oracle(sample);key='OPPORTUNITY_POSITION/LEX90_M2_10';pred=dict(seen_true_unseen_chosen_pair_among_supported_mistakes=groups[key]['wrong_supported_seen_true_unseen_mode']>=1,selected_training_raw_collision_exists=groups[key]['training_raw_collision_cases']>=1,full_corpus_single_word_map_has_unavoidable_error=fo['minimum_errors']>=1,RAW_lookup_exact_less_than_sealed492=l['exact']<492);s=encode(dict(case_records=500,model_diagnostics=groups,RAW_LOOKUP=l,full_corpus_single_map_oracle=fo,sample_fold_raw_oracle=so,predictions=pred,joint_descriptive_pass=all(pred.values()),oracle_uses_answers_not_decoder=True,same_previously_exposed_historical_source=True,no_native_or_calibrated_confidence_claim=True));assert s==load(o/'summary.json')
    prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=111,eligible_source_records=59158,fold_pair_count_rows=pairrows,corpus_collision_groups=len(collision),diagnostic_records=500,model_diagnostics=2000,exact_prior_channel_joint_ratio_checks=ratios,independent_oracle_bounds=2,all_pair_counts_collision_refs_lookup_abstentions_categories_source_annotations_ratios_oracle_limits_and_predictions_verified=True,oracle_not_decoder_explicit=True,no_native_or_calibrated_confidence_claim=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
