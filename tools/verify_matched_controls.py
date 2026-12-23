"""Validate E004b sources, saved samples and scientific checks without changing prior runs."""
import csv,hashlib,json,math,subprocess,sys
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.matched_controls import quantile

def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def load(p):return json.loads((ROOT/p).read_text('utf-8-sig'))
def close(a,b):assert math.isclose(a,b,abs_tol=1e-12,rel_tol=1e-12),(a,b)

def main():
    base=ROOT/'results/E004b/v1';result=load('results/E004b/v1/results.json');checks=[]
    assert result['status']=='complete' and len(result['sources'])==27
    for p,h in result['provenance']['hashes'].items():assert sha(p)==h,p
    for p,h in result['artifacts'].items():assert sha('results/E004b/v1/'+p)==h,p
    assert load('results/E004b/v1/provenance.json')==result['provenance']
    for p in ['results/E002_training_baselines.json','results/E003/v1/results.json','results/E004a/v1/results.json']:
        for path,h in load(p)['provenance']['hashes'].items():assert sha(path)==h,path
    for p,h in load('results/research_session_validation.json')['result_hashes'].items():assert sha(p)==h,p
    checks.append('Frozen code/protocol/source hashes and previous experiment results preserved')
    for name in ['comparison_selected_manifest','historical_extension_manifest']:
        for item in load('data/metadata/'+name+'.json')['files']:
            blob=(ROOT/item['local_path']).read_bytes()
            assert hashlib.sha256(blob).hexdigest()==item['sha256']
            assert hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==item['git_blob_sha1']
    checks.append('Every selected/extension historical asset matches both SHA-256 and pinned Git blob')
    with (base/'samples.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==27*5*128
    assert len({(r['source'],r['panel'],r['budget'],r['replicate']) for r in rows})==len(rows)
    grouped=defaultdict(list)
    for row in rows:
        grouped[row['source'],row['panel'],int(row['budget'])].append(row)
        if row['panel']=='windows':
            n=int(row['budget']);assert [int(row[k]) for k in ['N1','N2','N3']]==[n,n-n//32,n-2*n//32]
        elif row['panel']=='within_token':assert all(int(row[k])==int(row['budget']) for k in ['N1','N2','N3'])
        else:assert int(row['token_count'])==256
        if row['panel']!='tokens':
            close(float(row['H2'])-float(row['H1']),float(row['h2_difference']))
            close(float(row['H3'])-float(row['H2']),float(row['h3_difference']))
            assert float(row['h2_paired_context'])>=-1e-12
    for source,record in result['sources'].items():
        for s in record['summaries']:
            samples=grouped[source,s['panel'],s['budget']]
            assert len(samples)==128 and {int(r['replicate']) for r in samples}==set(range(128))
            for key,value in s['metrics'].items():
                values=[float(r[key]) for r in samples]
                close(math.fsum(values)/128,value['mean'])
                for a,b in zip([quantile(values,.025),quantile(values,.975)],value['resampling_2.5_97.5']):close(a,b)
    checks.append('All 17,280 samples satisfy exact budgets; every saved mean/range reconstructs')
    with (base/'historical_minus_voynich.csv').open(encoding='utf-8',newline='') as f:contrasts=list(csv.DictReader(f))
    assert len(contrasts)==6*6*4
    idx={(name,s['panel'],s['budget']):s for name,r in result['sources'].items() for s in r['summaries']}
    for c in contrasts:
        a=idx[c['historical'],c['panel'],int(c['budget'])];b=idx[c['voynich'],c['panel'],int(c['budget'])]
        for m in ['h2_difference','h2_paired_context']:close(float(c[m]),a['metrics'][m]['mean']-b['metrics'][m]['mean'])
    split=load('data/metadata/folio_split.json')
    with (base/'eligibility.csv').open(encoding='utf-8',newline='') as f:eligible=list(csv.DictReader(f))
    assert len(eligible)==16392
    assert all(r['split']=='train' and split[r['folio_group']]['split']=='train' for r in eligible)
    for view in ['uncertain-split-v1','uncertain-join-v1']:
        assert result['sources']['IT|strict-v1']['summaries']==result['sources']['IT|'+view]['summaries']
    assert len(result['bijection_controls'])==6 and all(r['bijection_pass'] and r['max_absolute_difference']<1e-12 for r in result['bijection_controls'].values())
    expanded=[r for r in result['sources'].values() if r['metadata']['kind']=='reversible_expansion']
    assert len(expanded)==6 and all(r['metadata']['round_trip_pass'] for r in expanded)
    checks.append('144 mean contrasts reconstruct; eligibility is training-only; identical IT views and six bijections/round trips pass')
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    assert tests.returncode==0,tests.stdout+tests.stderr
    (base/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8')
    checks.append('Scientific correctness tests passed; detailed output saved beside this validation')
    output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'checks':checks,
        'result_sha256':sha('results/E004b/v1/results.json'),'test_output_sha256':sha('results/E004b/v1/unit_tests.txt'),
        'verification_script_sha256':sha('tools/verify_matched_controls.py')}
    (base/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))

if __name__=='__main__':main()
