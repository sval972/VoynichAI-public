"""Check preserved experiment provenance and independently reconstruct saved aggregates."""
from collections import defaultdict
from datetime import datetime,timezone
import csv,hashlib,json,math,platform,sqlite3,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read_csv(p):
    with (ROOT/p).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def close(a,b):assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b)
def check_hashes(hashes):
    for p,h in hashes.items():assert sha(p)==h,p

def main():
    checks=[]
    for v in load('data/metadata/download_manifest.json').values():assert sha(v['local_path'])==v['sha256']
    e002=load('results/E002_training_baselines.json')
    check_hashes(e002['provenance']['hashes'])
    old=load('results/E002_artifact_manifest.json')
    assert sha(old['source_result'])==old['source_result_sha256']
    assert sha(old['line_metrics_file'])==old['line_metrics_sha256']
    checks.append('Original raw sources and E002 code/data/protocol/result/export hashes preserved')
    e003=load('results/E003/v1/results.json')
    check_hashes(e003['provenance']['hashes'])
    for p,v in e003['artifacts'].items():assert sha('results/E003/v1/'+p)==v['sha256']
    lines=read_csv('results/E003/v1/line_metrics.csv')
    eligibility=read_csv('results/E003/v1/eligibility.csv')
    assert all(r['split']=='train' for r in lines+eligibility)
    assert len({(r['source_id'],r['policy'],r['locus_id']) for r in lines})==len(lines)
    split=load('data/metadata/folio_split.json')
    assert all(split[r['folio_group']]['split']=='train' for r in lines+eligibility)
    by_view=defaultdict(list)
    for r in lines:
        by_view[r['source_id'],r['policy']].append(r)
        for endpoint in ['first','last']:
            close(float(r[endpoint+'_minus_interior']),float(r[endpoint+'_length'])-float(r['interior_mean_length']))
    for (source,policy),rows in by_view.items():
        summary=e003['witnesses'][source]['policies'][policy]['summary']
        assert len(rows)==summary['loci']
        assert sum(int(r['token_count']) for r in rows)==summary['tokens']
        for endpoint in ['first','last']:
            key=endpoint+'_minus_interior'
            close(sum(float(r[key]) for r in rows)/len(rows),summary['mean_'+key])
    deltas=read_csv('results/E003/v1/paired_deltas.csv')
    grouped=defaultdict(list)
    idx={(r['source_id'],r['policy'],r['locus_id']):r for r in lines}
    for d in deltas:
        group,policy=d['comparison'].split('|')
        if group=='IT_minus_ZL':a=idx['IT',policy,d['locus_id']];b=idx['ZL',policy,d['locus_id']]
        else:a=idx[group,'uncertain-split-v1',d['locus_id']];b=idx[group,'uncertain-join-v1',d['locus_id']]
        assert a['folio_group']==b['folio_group']==d['folio_group']
        for endpoint in ['first','last']:
            close(float(d[endpoint+'_delta']),float(a[endpoint+'_minus_interior'])-float(b[endpoint+'_minus_interior']))
        grouped[d['comparison']].append(d)
    for comparison,rows in grouped.items():
        group,label=comparison.split('|')
        summary=e003['cross_witness'][label]['paired'] if group=='IT_minus_ZL' else e003['witnesses'][group]['paired_spacing'][label]
        assert len(rows)==summary['loci']
        for key in ['first_delta','last_delta']:close(sum(float(r[key]) for r in rows)/len(rows),summary['endpoints'][key]['mean'])
    for s in ['ZL','IT']:
        summary=e003['witnesses'][s]['policies']['strict-v1']['summary']
        assert summary['loci']==e002['witnesses'][s]['position']['lines']
        for key in ['first_minus_interior','last_minus_interior']:close(summary['mean_'+key],e002['witnesses'][s]['position']['endpoints'][key]['effect_eva_codepoints'])
    checks.append('E003 inputs/exports match hashes; all line effects, paired deltas and aggregate means reconstruct on training loci')
    im=load('data/metadata/image_pilot_manifest.json')
    assert len(im['images'])==3
    for r in im['images']:assert sha(r['local_path'])==r['sha256'] and r['split']=='train'
    regions=load('data/metadata/image_audit_regions.json')
    for r in regions:assert sha(r['source'])==r['source_sha256'] and sha(r['local_path'])==r['sha256']
    review=load('results/E003/v1/image_review.json')
    check_hashes(review['provenance'])
    assert len(review['items'])==6 and all(not r['corpus_change'] and r['boundary_adjudication']=='unresolved' for r in review['items'])
    checks.append('Three source images, five source-pixel regions and six unresolved audit records are provenance-linked')
    fig=load('results/E003/v1/figure_manifest.json')
    assert sha('results/E003/v1/results.json')==fig['source_result_sha256']
    assert sha('tools/plot_spacing.py')==fig['script_sha256']
    for p,h in fig['files'].items():assert sha('results/E003/v1/'+p)==h
    checks.append('Scientific figure linked to saved results and plotting code')
    for r in load('data/metadata/comparison_source_manifest.json')['files']:assert sha(r['path'])==r['sha256']
    e004=load('results/E004a/v1/results.json')
    check_hashes(e004['provenance']['hashes'])
    assert e004['status']=='pass'
    count=0
    for r in e004['controls']:
        for v in r['comparisons'].values():
            close(v['observed']-v['reference'],v['difference'])
            assert abs(v['difference'])<=v['tolerance'] and v['pass']
            count+=1
    assert count==16
    checks.append('Pinned historical assets and E004a implementation/protocol hashes intact; 16 reference comparisons pass')
    test=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    assert test.returncode==0,test.stdout+test.stderr
    testlog=ROOT/'logs/research_validation_tests.txt'
    testlog.write_text(test.stdout+test.stderr,encoding='utf-8')
    checks.append('Full scientific correctness suite passed; output and test-source hashes recorded')
    result={'verified_at':datetime.now(timezone.utc).isoformat(),'status':'pass','python':platform.python_version(),
        'checks':checks,'test_exit_code':test.returncode,'test_log_sha256':sha('logs/research_validation_tests.txt'),
        'test_sources':{p.relative_to(ROOT).as_posix():sha(p.relative_to(ROOT)) for p in sorted((ROOT/'tests').glob('test_*.py'))},
        'result_hashes':{p:sha(p) for p in ['results/E003/v1/results.json','results/E004a/v1/results.json','results/E003/v1/image_review.json']},
        'verification_script_sha256':sha('tools/verify_research_session.py')}
    (ROOT/'results/research_session_validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
