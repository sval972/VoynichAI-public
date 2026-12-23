from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import log2,isclose
import re,sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.research_checkpoint_helpers import check_guard
o=Path('results/E263/v1');reg=load('data/metadata/E263_preregistration.json');begin=time.perf_counter();check_guard('E263_normalized_abbreviation_prediction_v1')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_canonical_surface_probability','tests.test_abbreviation_rival_inventory'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 52 tests' in q.stderr
maps=reg['model_mappings'];contexts_exact=0
def expanded(word,mapping):
    y=''.join(mapping.get(c,c) for c in word);compressed=set();cursor=0
    for c in word:
        if c in mapping:compressed.add(cursor)
        cursor+=len(mapping.get(c,c))
    return y,compressed
def opportunities(y,mapping):
    inverse={v:k for k,v in mapping.items()}
    if not inverse:return []
    return [dict(start=m.start(),end=m.end(),piece=m.group(),alias=inverse[m.group()],position='START' if m.start()==0 else 'INNER',next=y[m.end()] if m.end()<len(y) else '$') for m in re.finditer('|'.join(map(re.escape,inverse)),y)]
def fit(pairs,mapping):
    counts=defaultdict(Counter);channel=defaultdict(Counter);pool=defaultdict(Counter);total=0
    for word,role in pairs:
        y,compressed=expanded(word,mapping);history='^^'+y
        for i,c in enumerate(y+'$'):counts[role,history[i:i+2]][c]+=1;total+=1
        for p in opportunities(y,mapping):flag=p['start'] in compressed;channel[role,p['piece'],p['position'],p['next']][flag]+=1;pool[p['piece']][flag]+=1
    return counts,channel,pool,total
def choose(state,role,p):
    _,channel,pool,_=state;key=role,p['piece'],p['position'],p['next'];count=channel[key] if key in channel else pool.get(p['piece'],{});return F(2*count.get(True,0)+1,2*sum(count.values())+2)
def probability(word,role,mapping,state):
    y,compressed=expanded(word,mapping);counts,_,_,_=state;alphabet=set('abcdefghijklmnopqrstuvwxyz')-set(mapping);history='^^'+y;canonical=F(1);surface=F(1)
    for i,c in enumerate(y+'$'):
        count=counts.get((role,history[i:i+2]),{});canonical*=F(10*count.get(c,0)+1,10*sum(count.values())+len(alphabet)+1)
    for p in opportunities(y,mapping):
        a=choose(state,role,p);surface*=a if p['start'] in compressed else 1-a
    return y,canonical,surface
def variants(y,role,mapping,state):
    choices=opportunities(y,mapping);out=[]
    for mask in range(1<<len(choices)):
        word=[];ptr=0;weight=F(1)
        for i,p in enumerate(choices):
            compressed=bool(mask&(1<<i));word.append(y[ptr:p['start']]);word.append(p['alias'] if compressed else p['piece']);prob=choose(state,role,p);weight*=prob if compressed else 1-prob;ptr=p['end']
        word.append(y[ptr:]);out.append((''.join(word),weight))
    return out
toy=[('fa','FIRST'),('tea','FIRST'),('pa','OTHER'),('kea','OTHER'),('ff','OTHER'),('kte','FIRST')];cases=emitted=0
for name,mapping in maps.items():
    if name=='RAW':continue
    state=fit(toy,mapping)
    for size in range(5):
        for seq in product('aekt',repeat=size):
            y=''.join(seq)
            for role in ('FIRST','OTHER'):
                out=variants(y,role,mapping,state);assert sum(w for _,w in out)==1 and len({x for x,_ in out})==len(out)
                for x,weight in out:
                    ey,_,sp=probability(x,role,mapping,state);assert ey==y and sp==weight
                cases+=1;emitted+=len(out)
assert dict(canonical_word_model_role_cases=cases,emitted_variants=emitted,exact_mass_one=True,unique_preimage=True)==load(o/'sourcefree_channel_qualification.json') and cases==2728
source=readgz('results/E262/v2/reference_records.jsonl.gz');folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');selected=[];excluded=[]
for i,r in enumerate(source):
    row=r['original_reference']['input_row'];assert split[row['folio_group']]['split']=='train';word=row['token'];reason=r['excluded_reason']
    if reason is None and re.search('c[tkfp]h',word):reason='BENCHED_TOKEN'
    item=dict(E262_reference_index=i,view=r['view'],original_reference=r['original_reference'],excluded_reason=reason,fold=folds[row['folio_group']]);(excluded if reason else selected).append(item)
assert excluded==readgz(o/'exclusion_records.jsonl.gz');saved=readgz(o/'prediction_records.jsonl.gz');models=load(o/'fold_models.json');ptr=mptr=fractions_checked=0
for view in ('ZL_strict-v1','IT_strict-v1'):
    rows=[r for r in selected if r['view']==view]
    for fold in range(5):
        fitting=[r for r in rows if r['fold']!=fold];targets=[r for r in rows if r['fold']==fold];assert fitting and targets
        pairs=[(r['original_reference']['input_row']['token'],'FIRST' if r['original_reference']['input_row']['token_index']==0 else 'OTHER') for r in fitting];states={name:fit(pairs,mapping) for name,mapping in maps.items()}
        for name,state in states.items():
            counts,channel,pool,total=state;options=''.join(c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in maps[name])+'$';lower=F(1,10*total+len(options));assert lower>0
            for key,count in counts.items():
                denominator=10*sum(count.values())+len(options);assert sum(F(10*count.get(c,0)+1,denominator) for c in options)==1 and F(10*count.get('$',0)+1,denominator)>=lower;contexts_exact+=1
            expected=dict(view=view,excluded_fold=fold,name=name,fitting_reference_indices=[r['E262_reference_index'] for r in fitting],target_reference_indices=[r['E262_reference_index'] for r in targets],training_characters_including_EOS=total,conditional_contexts=len(counts),channel_contexts=len(channel),EOS_lower_bound=[lower.numerator,lower.denominator],conditional_counts=[dict(role=k[0],context=k[1],counts=dict(sorted(v.items()))) for k,v in sorted(counts.items())],channel_counts=[dict(role=k[0],piece=k[1],position=k[2],next=k[3],uncompressed=v.get(False,0),compressed=v.get(True,0)) for k,v in sorted(channel.items())],pooled_channel_counts=[dict(piece=k,uncompressed=v.get(False,0),compressed=v.get(True,0)) for k,v in sorted(pool.items())]);assert expected==models[mptr];mptr+=1
        for r in targets:
            row=r['original_reference']['input_row'];role='FIRST' if row['token_index']==0 else 'OTHER';record=saved[ptr];assert {k:v for k,v in record.items() if k!='models'}==dict(**r,role=role)
            for name,mapping in maps.items():
                y,c,p=probability(row['token'],role,mapping,states[name]);t=c*p;actual=record['models'][name];assert actual['canonical']==y and actual['canonical_probability']==[c.numerator,c.denominator] and actual['surface_probability']==[p.numerator,p.denominator] and actual['total_probability']==[t.numerator,t.denominator]
                for key,prob in (('canonical_nll_bits',c),('surface_nll_bits',p),('nll_bits',t)):assert isclose(actual[key],log2(prob.denominator)-log2(prob.numerator),rel_tol=0,abs_tol=1e-10)
                fractions_checked+=3
            ptr+=1
        dump(o/'audit_progress.json',dict(view=view,fold=fold,references=ptr,exact_probability_fractions=fractions_checked,seconds=time.perf_counter()-begin));print(load(o/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>1200:dump(o/'audit_incomplete.json',dict(references=ptr,gates_not_scored=True));sys.exit(2)
assert ptr==len(saved)==len(selected) and mptr==len(models)==50
group_metrics={};metrics={}
for view in ('ZL_strict-v1','IT_strict-v1'):
    records=[r for r in saved if r['view']==view];groups=defaultdict(list)
    for r in records:groups[r['original_reference']['input_row']['folio_group']].append(r)
    group_metrics[view]={g:{name:dict(tokens=len(rs),total_bits=sum(x['models'][name]['nll_bits'] for x in rs),bits_per_token=sum(x['models'][name]['nll_bits'] for x in rs)/len(rs)) for name in maps} for g,rs in sorted(groups.items())}
    metrics[view]={name:dict(tokens=len(records),groups=len(groups),bits_per_token=sum(r['models'][name]['nll_bits'] for r in records)/len(records),equal_folio_bits_per_token=sum(group_metrics[view][g][name]['bits_per_token'] for g in groups)/len(groups),bits_per_original_character=sum(r['models'][name]['nll_bits'] for r in records)/sum(len(r['original_reference']['input_row']['token']) for r in records),canonical_bits_per_token=sum(r['models'][name]['canonical_nll_bits'] for r in records)/len(records),surface_bits_per_token=sum(r['models'][name]['surface_nll_bits'] for r in records)/len(records)) for name in maps}
assert group_metrics==load(o/'group_metrics.json')
pred=dict(A_beats_RAW_token_and_equal_folio_both_witnesses=all(s['ABBREV_A']['bits_per_token']<s['RAW']['bits_per_token'] and s['ABBREV_A']['equal_folio_bits_per_token']<s['RAW']['equal_folio_bits_per_token'] for s in metrics.values()),A_beats_B_token_both_witnesses=all(s['ABBREV_A']['bits_per_token']<s['ABBREV_B']['bits_per_token'] for s in metrics.values()),A_beats_both_allographs_token_both_witnesses=all(all(s['ABBREV_A']['bits_per_token']<s[n]['bits_per_token'] for n in ('ALLOGRAPH_A','ALLOGRAPH_B')) for s in metrics.values()))
assert dict(predictions=pred,joint_descriptive_pass=all(pred.values()),witness_metrics=metrics,original_reference_rows=len(source),selected_reference_rows=len(selected),excluded_reference_rows=len(excluded),prediction_records=len(saved),fold_models=50,proper_surface_probability_no_length_oracle=True,TRAIN_only=True,no_historical_representation_adoption=True)==load(o/'summary.json')
prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=52,independent_sourcefree_channel_cases=cases,independent_emitted_variants=emitted,original_reference_rows=len(source),eligible_prediction_records=ptr,independently_fitted_models=mptr,exact_conditional_context_normalizations=contexts_exact,exact_probability_fractions=fractions_checked,all_native_counts_roles_exclusions_probabilities_metrics_and_predictions_exact=True,no_protected_split_or_representation_adoption=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
