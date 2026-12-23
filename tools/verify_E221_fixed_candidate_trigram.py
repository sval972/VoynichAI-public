from pathlib import Path
from hashlib import sha256
from collections import Counter
from fractions import Fraction as F
from itertools import product
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
O=Path('results/E221/v1');reg=load('data/metadata/E221_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();begin=time.perf_counter()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_ngram_key','tests.test_E221_trigram_helpers'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 32 tests' in q.stderr
letters=load('results/E218/v1/letters.json');roles=load('results/E212/v2/roles_frozen.json');counts=load(O/'context_counts.json');oldcounts=load('results/E212/v2/context_counts.json');oldweights=load('results/E212/v2/context_weights.json');newweights=load(O/'context_weights.json')
# Independent span selection, exact normalization, prefix inclusion and per-position counts.
for lang in ('LA','EN'):
    permitted=set(roles[lang]['context_fit']);remaining=100000;parts=[];audit=[]
    for p in readgz(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz'):
        assert p['usage']=='fit'
        if p['group'] not in permitted:continue
        spans=[s for s in p['spans'] if s.get('kind')=='word' and s.get('eligible')]
        raw=''.join(s['target'] for s in spans);assert not set(raw)-set('abcdefghijklmnopqrstuvwxyz')
        text=''.join('uu' if c=='w' else 'i' if c=='j' else 'c' if c=='k' else c for c in raw)
        if not text:continue
        used=text[:remaining];parts.append(used)
        audit.append(dict(language=lang,group=p['group'],paragraph_id=p['paragraph_id'],source_paragraph_stream_sha256=sha256(text.encode()).hexdigest(),eligible_span_ids=[s['token_id'] for s in spans],used_characters=len(used),source_characters=len(text),truncated=len(used)<len(text)))
        remaining-=len(used)
        if not remaining:break
    assert remaining==0 and audit==readgz(f'results/E212/v2/context_fit_{lang}.jsonl.gz')
    tables={n:Counter({''.join(t):0 for t in product(letters,repeat=n)}) for n in (1,2,3)}
    for text in parts:
        for n in (1,2,3):
            for i in range(len(text)-n+1):tables[n][text[i:i+n]]+=1
    expected=dict(total=100000,paragraphs=len(parts),unigrams=dict(sorted(tables[1].items())),pairs=dict(sorted(tables[2].items())),triples=dict(sorted(tables[3].items())))
    assert counts[lang]==expected and {k:v for k,v in expected.items() if k!='triples'}==oldcounts[lang]
    for order in (2,3):
        exported={tuple(z['term']):F(*z['weight']) for z in newweights[lang][str(order)]}
        expectedweights={}
        for n in range(1,order+1):
            for ids in product(range(23),repeat=n):
                term=''.join(letters[i] for i in ids);den=100000+23 if n==1 else sum(tables[n][term[:-1]+c] for c in letters)+23
                expectedweights[ids]=F(23*(tables[n][term]+1),den)
        assert exported==expectedweights
        if order==2:
            assert {letters[t[0]]:[w.numerator,w.denominator] for t,w in exported.items() if len(t)==1}==oldweights[lang+'_bigram']['start']
            assert {''.join(letters[i] for i in t):[w.numerator,w.denominator] for t,w in exported.items() if len(t)==2}==oldweights[lang+'_bigram']['transition']
requests=load('results/E218/v1/requests.json');ledger=load('results/E218/v1/audit_only_truth.json');candidates=load(O/'candidates.json');saved=load(O/'scores.json');assert len(saved)==576
lookup={};literal_checks=0;old_checks=0
for i,(r,tr) in enumerate(zip(requests,ledger)):
    local=[]
    for arm in ('MATCHING','OTHER_LANGUAGE'):
        z=load(f'results/E218/v1/searches/{i:02d}_{arm}.json')
        for j,t in enumerate(z['result']['restarts']):local.append(dict(origin=arm,restart=j,key=t['key']))
    local.append(dict(origin='AUDIT_TRUE_KEY_NOT_RECOVERY',restart=None,key=tr['truth_key']))
    assert candidates[i]==dict(request_index=i,request_id=r['request_id'],candidates=local)
    for lang in ('LA','EN'):
        c=counts[lang]
        for order in (2,3):
            for j,z in enumerate(local):
                text=''.join(letters[z['key'][v]] for v in r['symbols']);score=F(1)
                for pos in range(len(text)):
                    term=text[max(0,pos-order+1):pos+1]
                    name=('unigrams','pairs','triples')[len(term)-1];table=c[name]
                    den=c['total']+23 if len(term)==1 else sum(table[term[:-1]+a] for a in letters)+23
                    score*=F(23*(table[term]+1),den)
                lookup[i,lang,order,j]=score;literal_checks+=1
                if order==2 and j<8:
                    arm=z['origin'];modellang=r['language'] if arm=='MATCHING' else ('EN' if r['language']=='LA' else 'LA')
                    if lang==modellang:
                        old=load(f'results/E218/v1/searches/{i:02d}_{arm}.json')['result']['restarts'][z['restart']]['score'];assert score==F(*old);old_checks+=1
for row in saved:
    score=lookup[row['request_index'],row['model_language'],row['order'],row['candidate_index']]
    assert row['request_id']==requests[row['request_index']]['request_id'] and row['score']==[score.numerator,score.denominator]
assert len({(r['request_index'],r['model_language'],r['order'],r['candidate_index']) for r in saved})==576
rows=[]
for i,(r,tr) in enumerate(zip(requests,ledger)):
    observed=sorted(set(r['symbols']));local=candidates[i]['candidates'];truthassignment=tuple(tr['truth_key'][v] for v in observed)
    for lang in ('LA','EN'):
        for order in (2,3):
            scores=[lookup[i,lang,order,j] for j in range(9)];T=scores[8]
            wrong=[j for j,z in enumerate(local[:8]) if tuple(z['key'][v] for v in observed)!=truthassignment]
            distinct={tuple(z['key'][v] for v in observed):scores[j] for j,z in enumerate(local)}
            best=max(scores[:8]);chosen=min((j for j in range(8) if scores[j]==best),key=lambda j:(tuple(local[j]['key']),j));key=local[chosen]['key'];decoded=''.join(letters[key[v]] for v in r['symbols'])
            rows.append(dict(request_index=i,request_id=r['request_id'],language=r['language'],kind=tr['kind'],model_language=lang,arm='MATCHING' if lang==r['language'] else 'OTHER_LANGUAGE',order=order,truth_strict_rank_with_duplicates=1+sum(s>T for s in scores[:8]),truth_distinct_observed_rank=1+sum(s>T for s in distinct.values()),truth_ties_with_retained_endpoints=sum(s==T for s in scores[:8]),wrong_candidates=len(wrong),wrong_endpoints_above_truth=sum(scores[j]>T for j in wrong),wrong_endpoints_tied_truth=sum(scores[j]==T for j in wrong),truth_strictly_above_all_wrong=all(T>scores[j] for j in wrong),distinct_observed_assignments=len(distinct),chosen_retained_endpoint=chosen,correct_characters=sum(a==b for a,b in zip(decoded,tr['literal_truth'])),target_characters=len(decoded),exact_retained_endpoint=decoded==tr['literal_truth'],oracle_not_solver_recovery=True))
stats=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for arm in ('MATCHING','OTHER_LANGUAGE'):
            for order in (2,3):
                rr=[z for z in rows if(z['language'],z['kind'],z['arm'],z['order'])==(lang,kind,arm,order)]
                stats.append(dict(language=lang,kind=kind,arm=arm,order=order,messages=len(rr),truth_above_all_wrong_messages=sum(z['truth_strictly_above_all_wrong'] for z in rr),messages_wrong_endpoint_above_truth=sum(z['wrong_endpoints_above_truth']>0 for z in rr),wrong_endpoint_comparisons_above_truth=sum(z['wrong_endpoints_above_truth'] for z in rr),retained_endpoint_correct_characters=sum(z['correct_characters'] for z in rr),target_characters=sum(z['target_characters'] for z in rr),exact_retained_endpoints=sum(z['exact_retained_endpoint'] for z in rr)))
natural={o:[z for z in rows if z['kind']=='natural' and z['arm']=='MATCHING' and z['order']==o] for o in (2,3)}
gates=dict(mathematical_and_source_exact=True,truth_above_every_wrong_natural_endpoint=all(z['truth_strictly_above_all_wrong'] for z in natural[3]),fewer_natural_messages_with_wrong_above_truth=sum(z['wrong_endpoints_above_truth']>0 for z in natural[3])<sum(z['wrong_endpoints_above_truth']>0 for z in natural[2]))
dump(O/'diagnostic_rows.json',rows);dump(O/'strata.json',stats);dump(O/'summary.json',dict(gates=gates,joint_objective_diagnostic_gate=all(gates.values()),scores=576,old_endpoint_scores_exact=old_checks,natural_matching_truth_above_all_wrong_by_order={str(o):sum(z['truth_strictly_above_all_wrong'] for z in natural[o]) for o in (2,3)},natural_matching_messages_wrong_above_by_order={str(o):sum(z['wrong_endpoints_above_truth']>0 for z in natural[o]) for o in (2,3)},no_search=True,oracle_insertion_not_recovery=True,prior_exposed_FIT=True))
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=32,independent_normalization_prefix_counts_weights=True,independent_literal_scores=literal_checks,old_endpoint_scores_exact=old_checks,new_helper_and_kernel_not_imported=True,candidates_all_origins_and_duplicates_retained=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'),flush=True)
