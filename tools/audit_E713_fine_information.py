"""Replay all reference draws and use independent entropy/event calculations."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
from hashlib import sha256
from math import fsum,log2
import gzip,json,sys,time,random,struct
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E709_entropy_oracle import decompose_by_entropy

def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
def matrix(pairs,n):
    m=[[0 for _ in range(n)] for __ in range(n)]
    for (a,b),v in pairs.items():m[a][b]=v
    return m
def exact_expected(lines,mode):
    result=Counter()
    for words in lines:
        if len(words)<2:continue
        if mode=='FIXED_EDGE' and len(words)==2:
            result[words[0][0],words[-1][1]]+=Fraction(1);continue
        random_words=words if mode=='FREE' else words[1:-1]; n=len(random_words)
        # Enumerate distinct occurrence identities, rather than marginal products.
        for i,left in enumerate(random_words):
            for j,right in enumerate(random_words):
                if i!=j:result[left[0],right[1]]+=Fraction(1,n)
        if mode=='FIXED_EDGE':
            for word in random_words:
                result[words[0][0],word[1]]+=Fraction(1,n)
                result[word[0],words[-1][1]]+=Fraction(1,n)
    return dict(sorted(result.items()))

def main():
    start=time.perf_counter();p=load('data/metadata/E713_preregistration.json')
    for path in ['data/metadata/E713_preregistration.json','data/metadata/E713_code_freeze.json',
                 'data/metadata/E713_output_freeze.json','data/metadata/E713_audit_code_freeze.json']:
        verify_bindings(load(path)['bindings'])
    source=read('results/E030/v1/records.jsonl.gz');members=load('results/E030/v1/memberships.json');split=load('data/metadata/folio_split.json')
    configurations=load('results/E712/v1/configurations.json');out=Path('results/E713/v1')
    saved_summaries=load(out/'summaries.json'); assert len(saved_summaries)==16
    receipt=load(out/'run_receipt.json');assert receipt['all_complete'] and receipt['fixtures']>=12
    total=0;maxerr=0;checked_edges=0;all_summaries=[]
    for k,config in enumerate(configurations):
        view,policy,cohort,rep=config['configuration'].split('|');ids=members[view+'|'+policy+'|'+cohort]
        rows=sorted([r for r in source if r['view']==view+'|'+policy and r['locus_id'] in set(ids)],key=lambda r:r['locus_id'])
        assert [r['locus_id'] for r in rows]==sorted(ids)
        data=load(Path(config['folder'])/'analysis.json');alphabet=[x['unit'] for x in data['preferences']];idx={u:i for i,u in enumerate(alphabet)};cls=[r['classification'] for r in data['preferences']]
        initials=Counter();finals=Counter();units=set();lines=[]
        for r in rows:
            assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
            words=[tuple(t) for t in r['tokens']] if rep=='EVA' else r['units']
            assert len(words)>=3
            for w in words:initials[w[0]]+=1;finals[w[-1]]+=1;units.update(w)
            lines.append([(idx[w[-1]],idx[w[0]]) for w in words])
        assert sorted(units)==alphabet
        assert data['preferences']==[dict(unit=u,initial=initials[u],final=finals[u],classification=1 if initials[u]>2*finals[u] else 2 if finals[u]>2*initials[u] else 0) for u in alphabet]
        pairs=Counter()
        for words in lines:
            for i in range(1,len(words)):pairs[words[i-1][0],words[i][1]]+=1
        observed=decompose_by_entropy(matrix(pairs,len(alphabet)),cls,cls)
        for j,mode in enumerate(p['modes']):
            folder=out/(config['configuration'].replace('|','_')+'_'+mode)
            expected=load(folder/'expected_table.json');truth=exact_expected(lines,mode)
            assert expected['alphabet']==alphabet and expected['classes']==cls
            assert expected['counts']==[[a,b,str(v.numerator),str(v.denominator)] for (a,b),v in truth.items()]
            denom=int(expected['integer_scale_denominator']);scaled={key:int(v*denom) for key,v in truth.items()}
            assert all(Fraction(scaled[key],denom)==v for key,v in truth.items())
            eterms=decompose_by_entropy(matrix(scaled,len(alphabet)),cls,cls)
            for name,value in eterms.items():
                error=abs(value-expected['terms'][name]);maxerr=max(maxerr,error);assert error<=p['information_tolerance']
            values={name:[] for name in observed};replicates=read(folder/'replicates.jsonl.gz');assert len(replicates)==p['replicate_count']
            for r,saved in enumerate(replicates):
                seed=p['seed']+1000000*k+100000*j+r;assert saved['seed']==seed and saved['replicate']==r
                rng=random.Random(seed);counts={};digest=sha256()
                for words in lines:
                    order=list(range(len(words)))
                    if mode=='FREE':rng.shuffle(order)
                    else:
                        inner=order[1:-1];rng.shuffle(inner);order=[order[0]]+inner+[order[-1]]
                        assert order[0]==0 and order[-1]==len(words)-1
                    digest.update(struct.pack('<'+'I'*len(order),*order))
                    for pos in range(1,len(order)):
                        pair=(words[order[pos-1]][0],words[order[pos]][1]);counts[pair]=counts.get(pair,0)+1
                assert saved['order_sha256']==digest.hexdigest()
                assert saved['counts']==[[a,b,n] for (a,b),n in sorted(counts.items())]
                assert sum(counts.values())==config['boundaries'];checked_edges+=sum(counts.values())
                terms=decompose_by_entropy(matrix(counts,len(alphabet)),cls,cls)
                for name,value in terms.items():
                    error=abs(value-saved['terms'][name]);maxerr=max(maxerr,error);assert error<=p['information_tolerance'],(config['configuration'],mode,r,name,error)
                    # Summary equality uses the frozen production numbers; independently
                    # checked entropy values may straddle a quantile by machine epsilon.
                    values[name].append(saved['terms'][name])
                total+=1;assert time.perf_counter()-start < p['phase_seconds']
            summary=load(folder/'summary.json');assert summary['configuration']==config['configuration'] and summary['mode']==mode and summary['replicates']==1024
            for name,sequence in values.items():
                s=summary['terms'][name];obs=s['observed'];assert abs(obs-observed[name])<=p['information_tolerance']
                mu=fsum(sequence)/len(sequence);ordered=sorted(sequence)
                quantiles={}
                for quant in (.025,.5,.975):
                    point=quant*(len(ordered)-1);a=int(point);b=min(a+1,len(ordered)-1)
                    quantiles[str(quant)]=ordered[a]+(point-a)*(ordered[b]-ordered[a])
                count=sum(v>=obs-p['information_tolerance'] for v in sequence)
                assert s==dict(observed=obs,reference_mean=mu,reference_quantiles=quantiles,signed_excess=obs-mu,
                    upper_count_with_conservative_ties=count,upper_rank_numerator=count+1,
                    upper_rank_denominator=1025,upper_rank=(count+1)/1025)
            all_summaries.append(summary)
    assert all_summaries==saved_summaries
    dump(out/'independent_audit.json',dict(all_complete=True,fixtures=receipt['fixtures'],mode_cells=len(all_summaries),
        replicates_replayed=total,boundary_events_rebuilt=checked_edges,max_information_error=maxerr,
        all_expected_tables_exact=True,all_seed_order_hashes_match=True,
        no_protected_text_opened=True,seconds=time.perf_counter()-start,no_language_meaning_or_key_claim=True))
    print(load(out/'independent_audit.json'))

if __name__=='__main__':main()
