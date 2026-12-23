"""Independent source reconstruction, counters, conditional recursion and metrics."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import log2
from itertools import product
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E267_control_spec import VARIANTS,toy_training


def extract(r):
    chunks=r['outside_chunks'];spans=r['spans'];assert len(chunks)==len(spans)+1
    raw=[];canon=[];events=[];pos=0
    for i in range(len(chunks)):
        raw.append(chunks[i]);canon.append(chunks[i])
        for c in chunks[i]:events.append(('START' if not pos else 'INNER',('LITERAL',c,c)));pos+=1
        if i<len(spans):
            a=spans[i]['facs']['text'];b=spans[i]['dipl']['text'];assert a and b
            raw.append(a);canon.append(b);events.append(('START' if not pos else 'INNER',('MARKED',b,a)));pos+=len(b)
    assert ''.join(raw)==r['facs'] and ''.join(canon)==r['dipl'];return events


def fit_counter(records):
    counts=Counter();contexts={'START':Counter(),'INNER':Counter()}
    for r in records:
        for context,event in extract(r):counts[event]+=1;contexts[context][event]+=1
    return counts,contexts


def oracle_model(counts,contexts,variant):
    markers=sorted(e for e in counts if e[0]=='MARKED')
    if variant=='MODE':
        selected={}
        for e in markers:
            old=selected.get(e[2])
            if old is None or (-counts[e],e[1])<(-counts[old],old[1]):selected[e[2]]=e
        markers=sorted(selected.values())
    byfirst=defaultdict(list)
    for e in markers:byfirst[e[1][0]].append(e)
    @lru_cache(None)
    def choices(suffix,context):
        available=[('LITERAL',suffix[0],suffix[0])]+[e for e in byfirst.get(suffix[0],()) if suffix.startswith(e[1])]
        total=F(sum(counts[e] for e in available))+F(len(available),2)
        probabilities=[(counts[e]+F(1,2))/total for e in available]
        if variant=='FULL_POSITION':
            c=contexts[context];den=F(sum(c[e] for e in available))+F(len(available),2)
            probabilities=[(p+(c[e]+F(1,2))/den)/2 for e,p in zip(available,probabilities)]
        assert sum(probabilities,F())==1;return tuple(zip(available,probabilities))
    @lru_cache(None)
    def probability(raw,canonical):
        @lru_cache(None)
        def back(i,j):
            if i==len(canonical):return F(j==len(raw))
            return sum((p*back(i+len(e[1]),j+len(e[2])) for e,p in choices(canonical[i:],'START' if i==0 else 'INNER') if raw[j:j+len(e[2])]==e[2]),F())
        return back(0,0)
    model=dict(variant=variant,alpha=[1,2],markers=[list(e) for e in markers],pooled=[dict(event=list(e),count=n) for e,n in sorted(counts.items())],contexts={c:[dict(event=list(e),count=n) for e,n in sorted(co.items())] for c,co in contexts.items()})
    return probability,choices,model


def independently_enumerate(choices,text):
    outputs=defaultdict(F);stack=[(0,'',F(1))];paths=0
    while stack:
        i,raw,mass=stack.pop()
        if i==len(text):outputs[raw]+=mass;paths+=1;continue
        for e,p in choices(text[i:],'START' if not i else 'INNER'):stack.append((i+len(e[1]),raw+e[2],mass*p))
    return outputs,paths


def metrics(rows,label):
    values=defaultdict(list)
    for r in rows:values[r['original_reference']['page_event_path']].append(r['models'][label]['nll_bits'])
    total=sum(r['models'][label]['nll_bits'] for r in rows)
    return dict(records=len(rows),pages=len(values),total_bits=total,bits_per_word=total/len(rows) if rows else None,equal_page_bits_per_word=sum(sum(v)/len(v) for v in values.values())/len(values) if values else None,page_metrics={g:dict(records=len(v),total_bits=sum(v),bits_per_word=sum(v)/len(v)) for g,v in sorted(values.items())})


if __name__=='__main__':
    begin=time.perf_counter();o=Path('results/E267/v1');reg=load('data/metadata/E267_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_conditional_abbreviation_channel'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 32 tests' in q.stderr,(q.stdout,q.stderr)
    expected=[];cases=outputs=paths=0;counts,contexts=fit_counter(toy_training())
    for label in VARIANTS:
        probability,choices,model=oracle_model(counts,contexts,label)
        for size in range(7):
            for seq in product('ab',repeat=size):
                text=''.join(seq);forms,np=independently_enumerate(choices,text);assert sum(forms.values(),F())==1;cases+=1;paths+=np
                for raw,p in forms.items():assert probability(raw,text)==p;outputs+=1;expected.append(dict(variant=label,canonical=text,surface=raw,probability_fraction=[p.numerator,p.denominator]))
    stored=readgz(o/'sourcefree_probabilities.jsonl.gz');sortkey=lambda r:(r['variant'],r['canonical'],r['surface'])
    assert sorted(expected,key=sortkey)==sorted(stored,key=sortkey)
    assert load(o/'sourcefree_counts.json')==dict(canonical_model_cases=cases,distinct_output_checks=outputs,enumerated_action_paths=paths,all_conditional_mass_one=True) and cases==381
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');decisions=[];eligible=[];source_events={}
    for i,r in enumerate(source):
        reason='ORIGINAL_'+r['status'] if r['status']!='accepted' else 'EMPTY_FORM' if not r['facs'] or not r['dipl'] else 'NO_PAGE_EVENT' if r['page_event_path'] is None else None
        held=None if reason else int(sha256(('E267-page-events-v1\0'+r['page_event_path']).encode('utf-8')).hexdigest(),16)%5
        decisions.append(dict(record_id=r['record_id'],source_path=r['source_path'],byte_start=r['byte_start'],byte_end=r['byte_end'],page_event_path=r['page_event_path'],original_status=r['status'],eligible=reason is None,excluded_reason=reason,fold=held))
        if reason is None:eligible.append(i);source_events[i]=extract(r)
    assert decisions==readgz(o/'source_decisions.jsonl.gz')
    predictions=readgz(o/'prediction_records.jsonl.gz');storedmodels=readgz(o/'fold_models.jsonl.gz');modelcount=exact=event_checks=0
    expected_order=[]
    for held in range(5):
        fitting=[i for i in eligible if decisions[i]['fold']!=held];targets=[i for i in eligible if decisions[i]['fold']==held];expected_order.extend(targets)
        counts,contexts=fit_counter(source[i] for i in fitting)
        functions={}
        for label in VARIANTS:
            probability,choices,m=oracle_model(counts,contexts,label);functions[label]=probability
            assert dict(fold=held,variant=label,fitting_source_indices=fitting,target_source_indices=targets,model=m)==storedmodels[modelcount];modelcount+=1
        rows=[r for r in predictions if r['fold']==held];assert [r['source_index'] for r in rows]==targets
        for n,r in enumerate(rows):
            index=r['source_index'];original=source[index];assert r['original_reference']==original and r['changed']==bool(original['spans'])
            assert r['original_events']==[dict(context=c,event=list(e)) for c,e in source_events[index]];event_checks+=len(source_events[index])
            for label,probability in functions.items():
                p=probability(original['facs'],original['dipl']);score=r['models'][label];assert score['probability_fraction']==[p.numerator,p.denominator] and score['supported']==bool(p)
                assert score['nll_bits'] is None if not p else abs(score['nll_bits']-(log2(p.denominator)-log2(p.numerator)))<1e-10
                exact+=1
            assert not r['models']['MODE']['supported'] or r['models']['FULL']['supported'];assert r['models']['FULL']['supported']==r['models']['FULL_POSITION']['supported']
            if n%1000==0:
                dump(o/'audit_progress.json',dict(held_fold=held,exact_probabilities=exact,seconds=time.perf_counter()-begin))
                if time.perf_counter()-begin>900:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,exact_probabilities=exact));sys.exit(2)
    assert [r['source_index'] for r in predictions]==expected_order and len(predictions)==len(eligible) and modelcount==15
    s=load(o/'summary.json');changed=[r for r in predictions if r['changed']]
    assert (s['original_records'],s['eligible_records'],s['changed_records'],s['original_pages'],s['excluded_records'])==(len(source),len(eligible),len(changed),len({source[i]['page_event_path'] for i in eligible}),len(source)-len(eligible))
    for label in VARIANTS:
        support=[r for r in predictions if r['models'][label]['supported']];cs=[r for r in changed if r['models'][label]['supported']]
        expected=dict(eligible_records=len(eligible),changed_records=len(changed),supported_records=len(support),unsupported_records=len(eligible)-len(support),supported_changed_records=len(cs),unsupported_changed_records=len(changed)-len(cs),changed_coverage=len(cs)/len(changed) if changed else None,full_set_mean_bits=metrics(support,label)['bits_per_word'] if len(support)==len(eligible) else None,full_set_loss_infinite=len(support)!=len(eligible),supported_only_metrics=metrics(support,label))
        assert expected==s['coverage'][label]
    for other in ('MODE','FULL_POSITION'):
        common=[r for r in predictions if r['models']['FULL']['supported'] and r['models'][other]['supported']]
        expected={scope:{label:metrics([r for r in common if scope=='ALL' or r['changed']],label) for label in ('FULL',other)} for scope in ('ALL','CHANGED')}
        assert expected==s['common_support_comparisons']['FULL_vs_'+other]
    pos=s['common_support_comparisons']['FULL_vs_FULL_POSITION'];c=s['coverage']
    pred=dict(FULL_changed_coverage_at_least_95pct=c['FULL']['changed_coverage'] is not None and c['FULL']['changed_coverage']>=.95,MODE_unsupported_changed_at_least_10pct=bool(changed) and c['MODE']['unsupported_changed_records']/len(changed)>=.10,FULL_POSITION_beats_FULL_token_and_equal_page_all_and_changed=all(pos[k]['FULL_POSITION']['records'] and pos[k]['FULL_POSITION']['bits_per_word']<pos[k]['FULL']['bits_per_word'] and pos[k]['FULL_POSITION']['equal_page_bits_per_word']<pos[k]['FULL']['equal_page_bits_per_word'] for k in ('ALL','CHANGED')))
    assert pred==s['predictions'] and all(pred.values())==s['joint_descriptive_pass']
    prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=32,sourcefree_canonical_model_cases=cases,sourcefree_distinct_outputs=outputs,sourcefree_action_paths=paths,original_records=len(source),eligible_records=len(eligible),original_event_checks=event_checks,independently_fitted_models=modelcount,exact_held_page_probability_fractions=exact,all_original_references_folds_counts_probabilities_metrics_and_predictions_exact=True,conditional_on_supplied_editorial_expansion=True,no_native_or_decipherment_claim=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
