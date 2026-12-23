"""Reproduce pinned published historical character metrics without reading Voynich text."""
import argparse,csv,hashlib,json,platform,sys,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.character_entropy import character_profile,reference_text

def sha(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',default='results/E004a/v1')
    args=ap.parse_args()
    out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Keep outputs inside VoynichAI')
    if out.exists() and any(out.iterdir()):raise FileExistsError('Preserve existing result version')
    started=time.perf_counter()
    manifest=json.loads((ROOT/'data/metadata/comparison_selected_manifest.json').read_text('utf-8'))
    for r in manifest['files']:
        assert sha(r['local_path'])==r['sha256'],r['local_path']
    base=ROOT/'data/raw/comparisons/lindemann_bowern/selected/Corpora'
    with (base/'Historical_texts_statistics.csv').open(encoding='utf-8',newline='') as f:
        expected={r['langs']:r for r in csv.DictReader(f)}
    rows=[]
    for name in ['Casebook_norm','Casebook_diplomatic']:
        profile=character_profile(reference_text((base/'Historical_texts'/name).read_bytes()))
        comparisons={}
        for field in ['char.len','char.size','char.h0','char.h1','char.H2','char.h2','char.H3','char.h3']:
            value=float(expected[name][field])
            tol=0 if field in ['char.len','char.size'] else 1e-10
            comparisons[field]={'observed':profile[field],'reference':value,'difference':profile[field]-value,
                                'tolerance':tol,'pass':abs(profile[field]-value)<=tol}
        rows.append({'source':name,'profile':profile,'comparisons':comparisons,'pass':all(v['pass'] for v in comparisons.values())})
    paths=['data/metadata/comparison_selected_manifest.json','experiments/E004a_reference_replication_protocol.md',
           'src/statistics/character_entropy.py','tools/run_reference_replication.py','tests/test_character_entropy.py']
    paths.extend(r['local_path'] for r in manifest['files'])
    result={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
            'provenance':{'hashes':{p:sha(p) for p in paths},'reference_commit':manifest['commit_sha']},
            'command':f'python tools/run_reference_replication.py --output {args.output}',
            'status':'pass' if all(r['pass'] for r in rows) else 'mismatch',
            'controls':rows,'normalized_minus_diplomatic_h2':rows[0]['profile']['char.h2']-rows[1]['profile']['char.h2'],
            'elapsed_seconds':time.perf_counter()-started,
            'scope':'Independent Python reproduction of eight published character statistics on two cleaned historical exports. No original-source cleaning replication, matched-size inference, or Voynich/holdout analysis.'}
    out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
