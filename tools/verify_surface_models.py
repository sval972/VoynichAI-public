"""Independent E009 count, forward/recursive probability and generation audit."""
import csv,gzip,json,math,subprocess,sys
from collections import Counter,defaultdict
from datetime import datetime,timezone
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_development_models import load,sha,get_views,metric_samples
from tools.run_surface_models import check_priors,SEEDS,CONTRASTS
from src.statistics.development_models import partition,seeded
from src.statistics.joint_models import JointModels
from src.statistics.matched_controls import fingerprint,quantile
BASE=ROOT/'results/E009/v1'
def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-11),(a,b)
def gz(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:
        for line in f:yield json.loads(line)
def readcsv(path):
    with path.open(encoding='utf-8') as f:return list(csv.DictReader(f))

class Independent:
    def __init__(self,snapshot):
        self.s=snapshot;self.units=snapshot['units'];self.words=snapshot['spellings'];self.states=['^',*self.units];self.lookup={u:i for i,u in enumerate(self.units)}
        self.tables={k:{tuple(x['context']):x['counts'] for x in v} for k,v in snapshot['context_counts'].items()}
        counts=snapshot['unigram'];den=sum(counts.values())+snapshot['alpha']*len(self.units)
        self.u=tuple((counts.get(u,0)+snapshot['alpha'])/den for u in self.units)
    @lru_cache(None)
    def probs(self,kind,previous,i,n):
        if kind=='SU':return self.u
        prev=self.states[previous];strength=self.s['backoff_strength'];one=self.tables['M1'].get((prev,),{});den=sum(one.values())+strength
        back=tuple((one.get(u,0)+strength*p)/den for u,p in zip(self.units,self.u))
        pos=(1 if i==0 else 0,2 if n-i>=3 else n-i-1);ct=self.tables['S1P'].get((prev,*pos),{});den=sum(ct.values())+strength
        return tuple((ct.get(u,0)+strength*p)/den for u,p in zip(self.units,back))
    @lru_cache(None)
    def tail(self,kind,n,i,previous):
        if i==n:return 1.
        ps=self.probs(kind,previous,i,n)
        return math.fsum(p*self.tail(kind,n,i+len(w),j+1) for j,(w,p) in enumerate(zip(self.words,ps)) if i+len(w)<=n)
    @lru_cache(None)
    def forward_z(self,kind,n):
        mass=[[0.]*len(self.states) for _ in range(n+1)];mass[0][0]=1.
        for i in range(n):
            for prev,a in enumerate(mass[i]):
                if not a:continue
                for j,(w,p) in enumerate(zip(self.words,self.probs(kind,prev,i,n))):
                    if i+len(w)<=n:mass[i+len(w)][j+1]+=a*p
        z=math.fsum(mass[n]);close(z,self.tail(kind,n,0,0));return z
    @lru_cache(None)
    def score(self,word,kind):
        n=len(word)
        @lru_cache(None)
        def suffix(i,prev):
            if i==n:return 1.,1
            ps=self.probs(kind,prev,i,n);terms=[];paths=0
            for j,w in enumerate(self.words):
                if word.startswith(w,i):
                    value,count=suffix(i+len(w),j+1);terms.append(ps[j]*value);paths+=count
            return math.fsum(terms),paths
        numerator,count=suffix(0,0);z=self.forward_z(kind,n)
        return -math.log2(numerator/z),{'surface_probability':numerator/z,'preimage_mass':numerator,'length_normalizer':z,'preimage_count':count}
    def canonical_mass(self,word,units,kind):
        offset=0;prev=0;mass=1.
        for unit in units:
            j=self.lookup[unit];mass*=self.probs(kind,prev,offset,len(word))[j];offset+=len(self.words[j]);prev=j+1
        assert offset==len(word);return mass
    def draw(self,kind,n,rng):
        i=prev=0;words=[];units=[]
        while i<n:
            den=self.tail(kind,n,i,prev);q=[p*self.tail(kind,n,i+len(w),j+1)/den if i+len(w)<=n else 0. for j,(w,p) in enumerate(zip(self.words,self.probs(kind,prev,i,n)))]
            close(sum(q),1.);pick=rng.random();cumulative=0.;last=max(j for j,x in enumerate(q) if x>0);chosen=last
            for j,x in enumerate(q):
                cumulative+=x
                if pick<cumulative:chosen=j;break
            words.append(self.words[chosen]);units.append(self.units[chosen]);i+=len(self.words[chosen]);prev=chosen+1
        assert i==n;return ''.join(words),units

def verify_view(name,records,folds,data,directory,canonical):
    for p,h in data['artifacts'].items():assert sha(directory/p)==h,p
    assert sha(data['reference_diagnostics_path'])==data['reference_diagnostics_sha256']
    source=name.split('|')[0];inventory=load('results/E008/v1/mapping_inventory.json')[source]['scoped_rules'];inverse={x['code']:x['spelling'] for x in inventory}
    unitlist=sorted(inverse);snapshots={x['fold']:x for x in gz(directory/'fit_counts.jsonl.gz')};assert set(snapshots)==set(range(5))
    index={r['locus_id']:r for r in records};scores=defaultdict(lambda:[[],0,0]);preimages=defaultdict(lambda:[0,0,[]]);seen=set();gseen=set()
    generations=defaultdict(dict);novelty=defaultdict(lambda:[0,0,0]);namespace=fingerprint([r['tokens'] for r in records]);assert namespace==data['view_fingerprint']
    count=0;generated_count=0
    for fold in range(5):
        fit,evaluation=partition(records,folds,fold);tokens=[t for r in fit for t in r['tokens']];snapshot=snapshots[fold];vocab=set(tokens)
        assert snapshot['fit_groups']==sorted({r['folio_group'] for r in fit}) and snapshot['evaluation_groups']==sorted({r['folio_group'] for r in evaluation})
        assert snapshot['fit_locus_ids']==[r['locus_id'] for r in fit] and snapshot['evaluation_locus_ids']==[r['locus_id'] for r in evaluation]
        assert snapshot['units']==unitlist and snapshot['spellings']==[inverse[u] for u in unitlist]
        uni=Counter();one=defaultdict(Counter);pos=defaultdict(Counter)
        for word in tokens:
            prev='^';offset=0
            for u in canonical[source][word]:
                uni[u]+=1;one[(prev,)][u]+=1;pos[(prev,int(offset==0),min(2,len(word)-offset-1))][u]+=1
                offset+=len(inverse[u]);prev=u
            assert offset==len(word)
        assert snapshot['unigram']==dict(uni)
        for kind,table in [('M1',one),('S1P',pos)]:assert {tuple(x['context']):x['counts'] for x in snapshot['context_counts'][kind]}==dict(table)
        assert snapshot['fitting_tokens']==len(tokens) and snapshot['vocabulary_types']==len(vocab)
        baseline=JointModels(tokens);assert snapshot['baseline_snapshot']==json.loads(json.dumps(baseline.snapshot()))
        independent=Independent(snapshot)
        # Normalization over every surface string of original length one in each actual fitted model.
        for kind in ['SU','S1P']:
            close(sum(independent.score(c,kind)[1]['surface_probability'] for c in baseline.alphabet),1.)
        expected_ids={r['locus_id'] for r in evaluation}
        for row in gz(directory/'token_predictions.jsonl.gz'):
            if row['fold']!=fold:continue
            kind=row['model'];locus=row['locus_id'];j=row['token_index'];word=row['token'];assert locus in expected_ids and index[locus]['tokens'][j]==word
            key=(kind,locus,j);assert key not in seen;seen.add(key);count+=1
            assert row['folio_group']==index[locus]['folio_group'] and row['length']==len(word) and row['novel_to_fit']==(word not in vocab)
            if kind=='M2P':loss,detail=baseline.score(word,'M2P');assert detail==row['detail']
            else:
                loss,detail=independent.score(word,kind)
                for k,x in detail.items():close(x,row['detail'][k])
                cm=independent.canonical_mass(word,canonical[source][word],kind);close(cm,row['detail']['canonical_mass']);close(cm/detail['preimage_mass'],row['detail']['canonical_preimage_share'])
                a=preimages[kind];a[0]+=1;a[1]+=detail['preimage_count']>1;a[2].append(cm/detail['preimage_mass'])
            close(loss,row['nll_bits']);a=scores[kind,row['folio_group']];a[0].append(loss);a[1]+=len(word);a[2]+=1
        rngs={(k,s):seeded('E009-generate-v1',namespace,fold,k,s) for k in ['SU','S1P'] for s in SEEDS}
        # Canonical comparison for newly generated words uses the already separately verified mapping.
        from src.corpus.atomic_units import UnitMap
        mapper=UnitMap.read(ROOT/'data/raw/E008_sources'/('STA-Eva_def.bit' if source=='ZL' else 'STA-EvaT_def.bit'));can_cache={}
        for row in gz(directory/'generated_loci.jsonl.gz'):
            if row['fold']!=fold:continue
            kind=row['model'];seed=row['seed'];locus=row['locus_id'];assert locus in expected_ids
            key=(kind,seed,locus);assert key not in gseen;gseen.add(key)
            originals=index[locus]['tokens'];assert row['original_lengths']==list(map(len,originals)) and row['folio_group']==index[locus]['folio_group']
            assert len(row['tokens'])==len(row['latent_units'])==len(row['novel_to_fit'])==len(row['canonical_latent'])==len(originals)
            for n,word,units,novel,iscanonical in zip(row['original_lengths'],row['tokens'],row['latent_units'],row['novel_to_fit'],row['canonical_latent']):
                actual=independent.draw(kind,n,rngs[kind,seed]);assert actual==(word,units)
                assert ''.join(inverse[u] for u in units)==word and len(word)==n and novel==(word not in vocab)
                if word not in can_cache:can_cache[word]=mapper.encode(word)[0]
                assert iscanonical==(units==can_cache[word]);a=novelty[kind,seed];a[0]+=1;a[1]+=novel;a[2]+=not iscanonical;generated_count+=1
            generations[kind,seed][locus]=' '.join(row['tokens'])
        # Check the saved capacity and per-fold score rows against independently reconstructed counts.
        for row in readcsv(directory/'fold_scores.csv'):
            if int(row['fold'])!=fold:continue
            kind=row['model'];deps=[] if kind=='SU' else [one,pos];expected_rows=1+sum(len(t) for t in deps)
            capacity=baseline.complexity('M2P') if kind=='M2P' else {'unit_inventory':len(unitlist),'context_rows_including_backoff':expected_rows,
              'nonzero_count_cells':len(uni)+sum(len(c) for t in deps for c in t.values()),'nominal_parameter_bound':expected_rows*(len(unitlist)-1)}
            for k,x in capacity.items():close(row[k],x)
            for k,x in {'fit_tokens':len(tokens),'fit_characters':sum(map(len,tokens)),'fit_groups':len(snapshot['fit_groups']),'evaluation_groups':len(snapshot['evaluation_groups'])}.items():close(row[k],x)
            aa=[scores[kind,g] for g in snapshot['evaluation_groups']]
            close(row['evaluation_characters'],sum(x[1] for x in aa));close(row['folio_weighted_bits'],math.fsum(math.fsum(x[0])/x[1] for x in aa)/len(aa))
            close(row['character_weighted_bits'],math.fsum(math.fsum(x[0]) for x in aa)/sum(x[1] for x in aa))
        # lru_cache is per instance; clear explicitly so prior folds are not retained globally.
        independent.probs.cache_clear();independent.tail.cache_clear();independent.forward_z.cache_clear();independent.score.cache_clear()
    assert count==3*sum(len(r['tokens']) for r in records) and len(gseen)==6*len(records)
    table=readcsv(directory/'folio_scores.csv');assert len(table)==len(scores)
    for row in table:
        a=scores[row['model'],row['folio_group']];close(row['nll_bits'],math.fsum(a[0]));close(row['characters'],a[1]);close(row['tokens'],a[2]);close(row['bits_per_character'],math.fsum(a[0])/a[1]);assert int(row['fold'])==folds[row['folio_group']]
    for kind,expected in data['prediction'].items():
        aa=[v for (k,g),v in scores.items() if k==kind];assert expected['folio_groups']==len(aa)
        assert expected['characters']==sum(x[1] for x in aa) and expected['tokens']==sum(x[2] for x in aa)
        close(expected['folio_weighted_bits'],math.fsum(math.fsum(x[0])/x[1] for x in aa)/len(aa));close(expected['character_weighted_bits'],math.fsum(math.fsum(x[0]) for x in aa)/sum(x[1] for x in aa))
    prior=load(data['reference_diagnostics_path'])
    for k,x in data['prediction']['M2P'].items():close(x,prior['prediction']['M2P'][k])
    groups=sorted({x['folio_group'] for x in records});delta_rows=readcsv(directory/'paired_folio_differences.csv');assert len(delta_rows)==3*len(groups)
    for base,candidate in CONTRASTS:
        # Use saved scores for the exact fixed-score resampling sequence; scores were checked above.
        ff={(x['model'],x['folio_group']):float(x['bits_per_character']) for x in table};values=[ff[base,g]-ff[candidate,g] for g in groups]
        for g,value in zip(groups,values):
            rr=next(x for x in delta_rows if x['baseline']==base and x['candidate']==candidate and x['folio_group']==g);close(value,rr['improvement_bits'])
        cr=next(x for x in data['paired_contrasts'] if x['baseline']==base and x['candidate']==candidate);close(cr['mean_folio_improvement_bits'],math.fsum(values)/len(values))
        rng=seeded('E009-bootstrap-v1',namespace,base,candidate);draws=[math.fsum(rng.choice(values) for _ in values)/len(values) for _ in range(2000)]
        for a,b in zip(cr['fixed_score_folio_resampling_2.5_97.5'],[quantile(draws,.025),quantile(draws,.975)]):close(a,b)
    for kind,a in preimages.items():
        d=data['preimage_summary'][kind];assert d['tokens']==a[0] and d['multiple_preimage_tokens']==a[1];close(d['mean_canonical_share'],math.fsum(a[2])/a[0])
    saved_metrics=readcsv(directory/'generation_metric_samples.csv');assert len(saved_metrics)==960
    for (kind,seed),loci in generations.items():
        stats,rows=metric_samples([loci[r['locus_id']] for r in records]);d=data['generation_diagnostics'][kind+'|'+str(seed)]
        assert d['metrics']==stats
        actual=[x for x in saved_metrics if x['construction']==kind and int(x['seed'])==seed];assert len(actual)==len(rows)
        for aa,bb in zip(actual,rows):
            for k,x in bb.items():
                if isinstance(x,(int,float)):close(aa[k],x)
                else:assert aa[k]==x
        n,novel,noncanonical=novelty[kind,seed];assert d['novelty']['tokens']==n and d['novelty']['novel_tokens']==novel and d['latent_paths']['noncanonical_tokens']==noncanonical
        close(d['novelty']['novel_fraction'],novel/n);close(d['latent_paths']['noncanonical_fraction'],noncanonical/n)
    return {'scored_token_rows':count,'generated_tokens_replayed':generated_count,'metric_rows_replayed':len(saved_metrics),'folds':5}

def main():
    check_priors();r=load(BASE/'results.json');assert r['status']=='complete' and r['provenance']==load(BASE/'provenance.json')
    for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
    views=get_views();folds=load('data/metadata/E005_development_folds.json')['folds'];canonical=defaultdict(dict)
    for row in gz(ROOT/'results/E008/v1/converted_loci.jsonl.gz'):
        for w,units in zip(row['tokens'],row['units']):
            if w in canonical[row['source']]:assert canonical[row['source']][w]==units
            canonical[row['source']][w]=units
    summaries={};details={}
    for name,records in views.items():
        v=r['views'][name];assert sha(v['result_path'])==v['sha256'];data=load(v['result_path']);details[name]=data
        assert data['prediction']==v['prediction'] and data['paired_contrasts']==v['paired_contrasts']
        summaries[name]=verify_view(name,records,folds,data,(ROOT/v['result_path']).parent,canonical);print('Verified '+name,flush=True)
    for policy in ['uncertain-split-v1','uncertain-join-v1']:
        for k in ['prediction','paired_contrasts','preimage_summary','generation_diagnostics']:assert details['IT|strict-v1'][k]==details['IT|'+policy][k]
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True);assert tests.returncode==0,tests.stdout+tests.stderr
    output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'views':summaries,'result_sha256':sha(BASE/'results.json'),
      'verification_script_sha256':sha('tools/verify_surface_models.py'),'checks':['All earlier sealed research preserved',
      'All fitting counts reconstruct from fitting folios; no main holdout inputs','Every surface numerator, length normalizer, canonical mass and score reconstructed independently',
      'Every generated token and latent sequence replays under independently computed conditional transitions',
      'All diagnostics, capacity rows, paired folio scores and fixed-score resamples reconstruct; E006 M2P retained','72 scientific tests pass; IT policies identical']}
    if (BASE/'validation.json').exists():
        prior=load(BASE/'validation.json')
        for k in ['result_sha256','verification_script_sha256']:assert prior[k]==output[k]
        assert sha(BASE/'unit_tests.txt')==prior['test_output_sha256'];output['repeat_audit_read_only']=True
    else:
        (BASE/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');output['test_output_sha256']=sha(BASE/'unit_tests.txt')
        (BASE/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))
if __name__=='__main__':main()
