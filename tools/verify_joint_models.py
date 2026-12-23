"""Audit E006 saved mixtures, fitting isolation, generations and metric budgets."""
import csv,gzip,hashlib,json,math,subprocess,sys
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.development_models import partition,seeded
from src.statistics.joint_models import JointModels,MODELS
from src.statistics.matched_controls import fingerprint,quantile,sample_panels
from tools.run_joint_models import get_views,check_priors,SEEDS,CONTRASTS

def load(p):return json.loads((ROOT/p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-11,abs_tol=1e-10),(a,b)
def csv_rows(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def lines(p):
    with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(x) for x in f]

def verify_view(name,records,folds,base,result):
    for p,h in result['artifacts'].items():assert sha(base/p)==h,p
    namespace=fingerprint([r['tokens'] for r in records]);assert namespace==result['view_fingerprint']
    index={r['locus_id']:r for r in records};assert len(index)==len(records)
    models={};snapshots=lines(base/'fit_counts.jsonl.gz');assert len(snapshots)==5
    for s in snapshots:
        fold=s['fold'];fit,evaluation=partition(records,folds,fold)
        model=JointModels([t for r in fit for t in r['tokens']]);models[fold]=model
        actual=model.snapshot();actual=json.loads(json.dumps(actual))
        for k,v in actual.items():assert s[k]==v,(name,fold,k)
        assert s['fit_locus_ids']==[r['locus_id'] for r in fit]
        assert s['evaluation_locus_ids']==[r['locus_id'] for r in evaluation]
        assert s['fit_groups']==sorted({r['folio_group'] for r in fit})
        assert s['evaluation_groups']==sorted({r['folio_group'] for r in evaluation})
        assert not set(s['fit_groups'])&set(s['evaluation_groups'])
    subgroups=defaultdict(lambda:[0.,0,0]);totals=defaultdict(lambda:[0.,0,0]);seen=set();observed_novel=[0,0]
    with gzip.open(base/'token_predictions.csv.gz','rt',encoding='utf-8',newline='') as f:
        for row in csv.DictReader(f):
            kind=row['model'];fold=int(row['fold']);locus=row['locus_id'];i=int(row['token_index']);r=index[locus]
            assert kind in MODELS and row['folio_group']==r['folio_group'] and folds[r['folio_group']]==fold
            token=r['tokens'][i];assert token==row['token'] and len(token)==int(row['length'])
            key=(kind,locus,i);assert key not in seen;seen.add(key)
            comp=json.loads(row['probability_components']);probs=comp['character_probabilities']
            assert len(probs)==len(token) and all(0<p<=1 for p in probs)
            charbits=-math.fsum(math.log2(p) for p in probs);close(charbits,comp['character_nll_bits'])
            model=models[fold];present=len(token) in model.by_length
            lex=model.lexical_counts.get(token,0)/len(model.by_length[len(token)]) if present else 0.
            weight=.5 if kind.endswith('_LEX') and present else 0.
            close(comp['lexical_probability'],lex);close(comp['lexical_weight'],weight)
            assert comp['missing_fitting_length']==(not present) and comp['character_model']==kind.removesuffix('_LEX')
            # Independent direct-probability arithmetic for these short real tokens.
            assert charbits<900,'Use high-precision arithmetic if a future token underflows'
            loss=-math.log2((1-weight)*2**(-charbits)+weight*lex);close(loss,row['nll_bits'])
            expected,detail=model.score(token,kind);close(expected,loss);assert comp==detail
            if weight and lex==0:close(loss,charbits+1)
            novel=token not in models[fold].vocabulary;assert int(row['novel_to_fit'])==int(novel)
            if kind=='M1P':observed_novel[0]+=1;observed_novel[1]+=novel
            category='missing_length' if not present else ('novel' if novel else 'known')
            sg=subgroups[kind,category];sg[0]+=loss;sg[1]+=len(token);sg[2]+=1
            a=totals[kind,r['folio_group']];a[0]+=loss;a[1]+=len(token);a[2]+=1
    assert len(seen)==len(MODELS)*sum(len(r['tokens']) for r in records)
    subgroup_rows=csv_rows(base/'subgroup_scores.csv');assert len(subgroup_rows)==len(subgroups)
    assert len(result['subgroup_scores'])==len(subgroups)
    for r in subgroup_rows+result['subgroup_scores']:
        a=subgroups[r['model'],r['category']];close(r['nll_bits'],a[0])
        assert int(r['characters'])==a[1] and int(r['tokens'])==a[2];close(r['bits_per_character'],a[0]/a[1])
    prior=load('results/E005/v1/'+name.replace('|','_')+'/results.json')
    assert result['prediction']['M1P']==prior['prediction']['M1P']
    assert result['generation_diagnostics']['observed']==prior['generation_diagnostics']['observed']
    score_rows=csv_rows(base/'folio_scores.csv');assert len(score_rows)==len(totals)
    for row in score_rows:
        bits,chars,tokens=totals[row['model'],row['folio_group']]
        close(bits,row['nll_bits']);assert chars==int(row['characters']) and tokens==int(row['tokens'])
        close(bits/chars,row['bits_per_character']);assert int(row['fold'])==folds[row['folio_group']]
    for kind in MODELS:
        values=[v for (m,g),v in totals.items() if m==kind];p=result['prediction'][kind]
        assert p['characters']==sum(v[1] for v in values) and p['tokens']==sum(v[2] for v in values)
        assert p['folio_groups']==len(values)
        close(p['folio_weighted_bits'],math.fsum(v[0]/v[1] for v in values)/len(values))
        close(p['character_weighted_bits'],math.fsum(v[0] for v in values)/sum(v[1] for v in values))
    fr=csv_rows(base/'fold_scores.csv');assert len(fr)==20
    for row in fr:
        fold=int(row['fold']);kind=row['model'];fit,evaluation=partition(records,folds,fold)
        fit_tokens=[t for r in fit for t in r['tokens']];groups={r['folio_group'] for r in evaluation}
        vals=[totals[kind,g] for g in groups]
        for k,v in models[fold].complexity(kind).items():assert int(row[k])==v
        assert int(row['fit_tokens'])==len(fit_tokens) and int(row['fit_characters'])==sum(map(len,fit_tokens))
        assert int(row['fit_vocabulary'])==len(set(fit_tokens)) and int(row['evaluation_groups'])==len(groups)
        assert int(row['fit_groups'])==len({r['folio_group'] for r in fit})
        assert int(row['evaluation_characters'])==sum(v[1] for v in vals)
        close(row['character_weighted_bits'],math.fsum(v[0] for v in vals)/sum(v[1] for v in vals))
        close(row['folio_weighted_bits'],math.fsum(v[0]/v[1] for v in vals)/len(vals))
    groups=sorted({r['folio_group'] for r in records});dr=csv_rows(base/'paired_folio_differences.csv')
    assert len(dr)==len(groups)*4
    for r in dr:
        a=totals[r['baseline'],r['folio_group']];b=totals[r['candidate'],r['folio_group']]
        close(r['improvement_bits'],a[0]/a[1]-b[0]/b[1])
    assert [(r['baseline'],r['candidate']) for r in result['paired_contrasts']]==CONTRASTS
    for r in result['paired_contrasts']:
        a=r['baseline'];b=r['candidate'];ds=[totals[a,g][0]/totals[a,g][1]-totals[b,g][0]/totals[b,g][1] for g in groups]
        close(r['mean_folio_improvement_bits'],math.fsum(ds)/len(ds))
        rng=seeded('E006-bootstrap-v1',namespace,a,b)
        draws=[math.fsum(rng.choice(ds) for _ in ds)/len(ds) for __ in range(2000)]
        for q,v in zip([.025,.975],r['fixed_score_folio_resampling_2.5_97.5']):close(quantile(draws,q),v)
    generated=lines(base/'generated_loci.jsonl.gz');assert len(generated)==len(records)*15
    pools=defaultdict(dict);novel_counts=defaultdict(lambda:[0,0,0]);rngs={}
    for r in generated:
        fold=r['fold'];kind=r['model'];seed=r['seed'];locus=r['locus_id'];orig=index[locus];model=models[fold]
        assert kind in (*MODELS,'LEX') and seed in SEEDS and fold==folds[orig['folio_group']] and r['folio_group']==orig['folio_group']
        assert r['original_lengths']==list(map(len,orig['tokens']))==list(map(len,r['tokens']))
        assert len(r['novel_to_fit'])==len(r['lexical_fallback'])==len(r['branches'])==len(r['tokens'])
        assert locus not in pools[kind,seed];pools[kind,seed][locus]=' '.join(r['tokens'])
        rk=(fold,kind,seed)
        if rk not in rngs:rngs[rk]=seeded('E006-generate-v1',namespace,fold,kind,seed)
        rng=rngs[rk]
        for token,length,novel,fallback,branch in zip(r['tokens'],r['original_lengths'],r['novel_to_fit'],r['lexical_fallback'],r['branches']):
            assert novel==(token not in model.vocabulary)
            expected,fb,br=model.draw(length,kind,rng);assert (token,fallback,branch)==(expected,fb,br)
            if kind=='LEX' or kind.endswith('_LEX'):
                assert fallback==(length not in model.by_length)
                if branch=='lexical':assert token in model.by_length[length] and not novel
                if fallback:assert branch==('U_fallback' if kind=='LEX' else 'character_fallback')
            else:assert not fallback and branch=='character'
            nc=novel_counts[kind,seed];nc[0]+=1;nc[1]+=novel;nc[2]+=fallback
    diagnostics=result['generation_diagnostics'];assert len(diagnostics)==16
    obs=diagnostics['observed']['novelty'];assert obs['tokens']==observed_novel[0] and obs['novel_tokens']==observed_novel[1]
    close(obs['novel_fraction'],observed_novel[1]/observed_novel[0]);assert obs['lexical_fallback_tokens']==0
    metric_rows=csv_rows(base/'generation_metric_samples.csv');assert len(metric_rows)==2560
    grouped=defaultdict(list);unique=set()
    for row in metric_rows:
        key=(row['construction'],row['seed'],row['panel'],int(row['budget']))
        uid=(*key,int(row['replicate']));assert uid not in unique;unique.add(uid);grouped[key].append(row)
        n=int(row['budget'])
        if row['panel']=='windows':assert n in [512,2048] and [int(row[k]) for k in ['N1','N2','N3']]==[n,n-n//32,n-2*n//32]
        elif row['panel']=='within_token':assert n in [128,512] and all(int(row[k])==n for k in ['N1','N2','N3'])
        else:assert row['panel']=='tokens' and n==int(row['token_count'])==256
        if row['panel']!='tokens':
            close(float(row['H2'])-float(row['H1']),row['h2_difference'])
            close(float(row['H3'])-float(row['H2']),row['h3_difference'])
    for key,d in diagnostics.items():
        if key=='observed':kind='observed';seed='';segments=[' '.join(r['tokens']) for r in records]
        else:
            kind,seed=key.split('|');nc=novel_counts[kind,int(seed)];v=d['novelty']
            assert [v['tokens'],v['novel_tokens'],v['lexical_fallback_tokens']]==nc;close(v['novel_fraction'],nc[1]/nc[0])
            assert set(pools[kind,int(seed)])==set(index)
            segments=[pools[kind,int(seed)][r['locus_id']] for r in records]
        replay={(r['panel'],r['budget']):r for r in sample_panels(segments,fingerprint(segments),0)}
        assert len(d['metrics'])==5
        for stat in d['metrics']:
            samples=grouped[kind,seed,stat['panel'],stat['budget']]
            assert len(samples)==stat['replicates']==32 and {int(r['replicate']) for r in samples}==set(range(32))
            first=next(r for r in samples if r['replicate']=='0')
            for k,v in replay[stat['panel'],stat['budget']].items():
                if k not in ['panel','budget']:close(first[k],v)
            for k,v in stat['metrics'].items():
                values=[float(r[k]) for r in samples];close(math.fsum(values)/32,v['mean'])
                for q,z in zip([.025,.975],v['resampling_2.5_97.5']):close(quantile(values,q),z)
    return {'predicted_tokens_across_models':len(seen),'generated_loci':len(generated),'metric_rows':len(metric_rows)}

def main():
    base=ROOT/'results/E006/v1';result=load(base/'results.json');assert result['status']=='complete'
    check_priors();assert result['provenance']==load(base/'provenance.json')
    for p,h in result['provenance']['hashes'].items():assert sha(p)==h,p
    folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json')
    assert len(folds)==47 and all(split[g]['split']=='train' for g in folds)
    views=get_views();assert set(views)==set(result['views']);summary={};details={}
    for name,records in views.items():
        r=result['views'][name];assert sha(r['result_path'])==r['sha256'];data=load(r['result_path']);details[name]=data
        assert data['prediction']==r['prediction'] and data['paired_contrasts']==r['paired_contrasts']
        summary[name]=verify_view(name,records,folds,(ROOT/r['result_path']).parent,data)
        print('Verified '+name,flush=True)
    for view in ['uncertain-split-v1','uncertain-join-v1']:
        for key in ['prediction','paired_contrasts','generation_diagnostics']:
            assert details['IT|strict-v1'][key]==details['IT|'+view][key]
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    assert tests.returncode==0,tests.stdout+tests.stderr
    repeated=(base/'validation.json').exists()
    if not repeated:(base/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8')
    output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),
      'checks':['Prior frozen code, protocols, result and report manifests preserved',
        'Every saved fitting count reconstructed from fitting folios only; main holdouts excluded',
        'Every component probability, token mixture loss, subgroup/aggregate, fold support and paired range reconstructs; E005 M1P unchanged',
        'Every generated token and mixture branch replays; lengths, fit-only novelty and distinct fallback rules verified',
        'All 15,360 metric rows satisfy budgets; all summaries reconstruct; replicate zero replays for every pool',
        'All three identical IT policy views reproduce identical predictions and generations',
        'Scientific test suite passes; older test/validation artifacts untouched'],
      'views':summary,'result_sha256':sha(base/'results.json'),'test_output_sha256':sha(base/'unit_tests.txt'),
      'verification_script_sha256':sha('tools/verify_joint_models.py')}
    if repeated:
        prior=load(base/'validation.json');assert prior['result_sha256']==output['result_sha256']
        assert prior['test_output_sha256']==output['test_output_sha256']
        assert prior['verification_script_sha256']==output['verification_script_sha256']
        output['repeat_audit_read_only']=True
    else:(base/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))
if __name__=='__main__':main()
