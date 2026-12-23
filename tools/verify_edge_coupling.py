"""Independently reconstruct all E010 edges, permutations and information totals."""
import csv,gzip,hashlib,json,math,random,statistics,subprocess,sys
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_development_models import load,sha
from tools.run_edge_coupling import check_priors
from tools.verify_unit_audit import independent_encode
from src.statistics.spacing import apply_policy,POLICIES
BASE=ROOT/'results/E010/v1'

def gz(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:
        for line in f:yield json.loads(line)
def csvrows(path):
    with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def close(a,b):assert math.isclose(float(a),float(b),abs_tol=2e-11,rel_tol=1e-10),(a,b)
def mi(counts):
    n=sum(counts.values());a=Counter();b=Counter()
    for (x,y),v in counts.items():a[x]+=v;b[y]+=v
    entropy=lambda nums:-math.fsum(v/n*math.log2(v/n) for v in nums)
    return entropy(a.values())+entropy(b.values())-entropy(counts.values())
def rng_for(namespace,rep):
    digest=hashlib.sha256(f'E010-right-edge-v1|{namespace}|{rep}'.encode()).digest()
    return random.Random(int.from_bytes(digest[:16],'big'))
def source_views():
    ans=defaultdict(list)
    with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line)
            if r['split']!='train' or r['source_id'] not in ['ZL','IT']:continue
            for policy in POLICIES:
                v=apply_policy(r,policy)
                if v['policy_eligible']:ans[r['source_id']+'|'+policy].append({'locus_id':r['locus_id'],'folio_group':r['folio_group'],'tokens':v['policy_tokens']})
    return {k:sorted(v,key=lambda r:r['locus_id']) for k,v in ans.items()}

def verify_view(name,records,folds,data,directory,rules):
    for p,h in data['artifacts'].items():assert sha(directory/p)==h,p
    namespace=hashlib.sha256(json.dumps([r['tokens'] for r in records],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    assert namespace==data['namespace']
    idx={r['locus_id']:r for r in records};pools={('observed',0):{r['locus_id']:r['tokens'] for r in records}}
    for exp,kinds,seeds in [('E006',['M2P','M2P_LEX'],[20261011,20261012,20261013]),('E009',['SU','S1P'],[20261021,20261022,20261023])]:
        for k in kinds:
            for s in seeds:pools[k,s]={}
        for row in gz(ROOT/'results'/exp/'v1'/name.replace('|','_')/'generated_loci.jsonl.gz'):
            if row['model'] not in kinds:continue
            key=row['model'],row['seed'];assert key in pools and row['locus_id'] not in pools[key]
            orig=idx[row['locus_id']]
            assert row['fold']==folds[orig['folio_group']] and row['folio_group']==orig['folio_group']
            assert row['original_lengths']==[len(t) for t in orig['tokens']]==[len(t) for t in row['tokens']]
            pools[key][row['locus_id']]=row['tokens']
    assert len(pools)==13 and all(set(pool)==set(idx) for pool in pools.values())
    canonical={};edge_sets=defaultdict(list);seen=set();edge_rows=0
    for row in gz(directory/'locus_edges.jsonl.gz'):
        model,seed,representation,locus=(row[k] for k in ['model','seed','representation','locus_id'])
        key=model,seed,representation
        assert (*key,locus) not in seen;seen.add((*key,locus))
        orig=idx[locus];words=pools[model,seed][locus]
        assert row['original_lengths']==[len(t) for t in orig['tokens']]
        assert row['fold']==folds[orig['folio_group']] and row['folio_group']==orig['folio_group']
        if representation=='EVA':units=[list(w) for w in words]
        else:
            assert representation=='STA';units=[]
            for w in words:
                if w not in canonical:canonical[w]=[s['code'] for s in independent_encode(w,rules)]
                units.append(canonical[w])
        left=[u[-1] for u in units[:-1]];right=[u[0] for u in units[1:]]
        assert row['left']==left and row['right']==right
        edge_sets[key].append((locus,left,right));edge_rows+=1
    assert edge_rows==len(records)*26 and len(edge_sets)==26
    for items in edge_sets.values():assert [t[0] for t in items]==[r['locus_id'] for r in records]
    n=sum(len(r['tokens'])-1 for r in records)
    denominator={'loci':len(records),'tokens':sum(len(r['tokens']) for r in records),'boundaries':n,
      'loci_with_two_or_more_boundaries':sum(len(r['tokens'])>=3 for r in records),
      'movable_boundaries':sum(len(r['tokens'])-1 for r in records if len(r['tokens'])>=3),'folio_groups':len({r['folio_group'] for r in records})}
    assert denominator==data['denominators']
    measured=defaultdict(dict);rawcells={};count_rows=0
    for row in gz(directory/'joint_counts.jsonl.gz'):
        key=row['model'],row['seed'],row['representation'];rep=row['replicate'];assert rep not in measured[key] and rep in range(-1,100)
        rng=rng_for(namespace,rep);counts=Counter()
        for locus,left,right in edge_sets[key]:
            positions=list(range(len(right)))
            if rep>=0:
                # Independent index-based Fisher-Yates, matching Python Random.shuffle.
                for i in range(len(positions)-1,0,-1):
                    j=rng._randbelow(i+1);positions[i],positions[j]=positions[j],positions[i]
            for a,j in zip(left,positions):counts[a,right[j]]+=1
        saved={(a,b):v for a,b,v in row['counts']};assert len(saved)==len(row['counts']) and counts==saved and sum(counts.values())==n
        value=mi(counts);close(row['mi_bits'],value);measured[key][rep]=value
        if rep==-1:rawcells[key]=len(counts)
        count_rows+=1
    assert count_rows==26*101 and len(measured)==26
    summ_csv=csvrows(directory/'summary.csv');assert len(summ_csv)==26
    lookup={}
    for row,saved in zip(data['summary'],summ_csv):
        key=row['model'],row['seed'],row['representation'];values=measured[key];assert set(values)==set(range(-1,100))
        per=[values[i] for i in range(100)];mean=statistics.mean(per);sd=statistics.stdev(per)
        expected={**denominator,'raw_occupied_cells':rawcells[key],'raw_mi_bits':values[-1],'permutation_mean_bits':mean,
          'permutation_sd_bits':sd,'permutation_mean_mc_se_bits':sd/10,'corrected_mi_bits':values[-1]-mean,'permutations':100}
        for k,v in expected.items():close(row[k],v);close(saved[k],v)
        for k in ['model','seed','representation']:assert str(row[k])==saved[k]
        lookup[key]=row
    per_csv=csvrows(directory/'permutation_statistics.csv');assert len(per_csv)==2600
    seen=set()
    for row in per_csv:
        key=row['model'],int(row['seed']),row['representation'];rep=int(row['replicate']);assert rep in range(100) and (*key,rep) not in seen;seen.add((*key,rep))
        close(row['mi_bits'],measured[key][rep])
    contrast_csv=csvrows(directory/'contrasts.csv');assert len(contrast_csv)==len(data['contrasts'])==24
    for row,saved in zip(data['contrasts'],contrast_csv):
        rep=row['representation'];key=row['model'],row['seed'],rep
        value=lookup['observed',0,rep]['corrected_mi_bits']-lookup[key]['corrected_mi_bits']
        close(row['observed_minus_generated_corrected_bits'],value);close(saved['observed_minus_generated_corrected_bits'],value)
        for k in ['model','seed','representation']:assert str(row[k])==saved[k]
    return {'locus_edge_rows':edge_rows,'joint_count_tables_reconstructed':count_rows,'permutation_statistics':len(per_csv),'pools':13,'representations':2,'boundaries_per_pool':n}

def main():
    check_priors();root=load(BASE/'results.json');assert root['status']=='complete' and root['provenance']==load(BASE/'provenance.json')
    for p,h in root['provenance']['hashes'].items():assert sha(p)==h,p
    folds=load('data/metadata/E005_development_folds.json')['folds'];maps=load('results/E008/v1/mapping_inventory.json')
    details={};checked={}
    for name,records in sorted(source_views().items()):
        v=root['views'][name];assert sha(v['result_path'])==v['sha256'];d=load(v['result_path']);details[name]=d
        assert d['summary']==v['summary'] and d['contrasts']==v['contrasts']
        checked[name]=verify_view(name,records,folds,d,(ROOT/v['result_path']).parent,maps[name.split('|')[0]]['scoped_rules'])
        print('Verified '+name,flush=True)
    for policy in ['uncertain-join-v1','uncertain-split-v1']:
        for k in ['summary','contrasts','denominators','namespace']:assert details['IT|strict-v1'][k]==details['IT|'+policy][k]
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    assert tests.returncode==0,tests.stdout+tests.stderr
    output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'views':checked,'result_sha256':sha(BASE/'results.json'),
      'verification_script_sha256':sha('tools/verify_edge_coupling.py'),'checks':['Earlier frozen artifacts intact; training-only eligibility and exact generated templates verified',
      'Independent interval packing verifies every canonical STA edge','All per-line pairs and all randomized joint tables reconstruct',
      'Independent entropy identity reproduces MI, correction, Monte Carlo SE and model contrasts','IT policy invariance exact; 80 scientific tests pass']}
    if (BASE/'validation.json').exists():
        prior=load(BASE/'validation.json')
        for k in ['result_sha256','verification_script_sha256']:assert prior[k]==output[k]
        assert sha(BASE/'unit_tests.txt')==prior['test_output_sha256'];output['repeat_audit_read_only']=True
    else:
        (BASE/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');output['test_output_sha256']=sha(BASE/'unit_tests.txt')
        (BASE/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))
if __name__=='__main__':main()
