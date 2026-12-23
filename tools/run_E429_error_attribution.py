from pathlib import Path
import sys,time,itertools,gzip,json,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.optimal_edit_attribution import alignment_attribution
from tools.E429_error_summary import summarize,comparisons
p=load('data/metadata/E429_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E429/v1');start=time.monotonic()
if '--qualification-only' in sys.argv:
    o.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest',*p['fixture_modules']],capture_output=True,text=True);(o/'fixtures.stdout.txt').write_text(q.stdout,encoding='utf8');(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 18 tests' in q.stderr
    seq=[list(x) for n in range(4) for x in itertools.product((97,98),repeat=n)];dump(o/'qualification_grid.json',[alignment_attribution(a,b) for a,b in itertools.product(seq,repeat=2)]);print('225 source-free qualification pairs ready');raise SystemExit(0)
assert load(o/'qualification_validation.json')['status']=='pass';assert not (o/'attributions.jsonl.gz').exists();records=[];status='incomplete'
try:
    raw=load('results/E402/v1/training_records.json');cases=load('results/E428/v1/case_manifest.json');indices=load('results/E401/v1/pilot_row_selection.json')['row_indices'];ledger=load('results/E401/v1/source_role_ledger.json');assert len(cases)==96 and len(raw)==32 and [r['row_index'] for r in raw]==indices
    with gzip.open(o/'attributions.jsonl.gz','wt',encoding='utf8') as f:
        for i,c in enumerate(cases):
            assert time.monotonic()-start<p['maximum_seconds'];r=raw[c['position']];assert c['row_index']==r['row_index'] and ledger[r['row_index']]['role']=='TRAIN' and c['prediction'] is not None and c['strict_decode_error'] is None
            a=r['target_codepoints'] if c['kind']=='source' else [];assert r['target_codepoints']==list(map(ord,r['raw_text']));b=list(map(ord,c['prediction']));z=dict(position=c['position'],row_index=c['row_index'],id=c['id'],kind=c['kind'],role=c['role'],timing_status=c['target_timing']['literal']['status'] if c['kind']=='source' else None,attribution=alignment_attribution(a,b));assert z['attribution']['edit_distance']==c['primary']['raw_errors'];records.append(z);f.write(json.dumps(z,ensure_ascii=False)+'\n');f.flush()
            if (i+1)%24==0:print(dict(completed_cases=i+1),flush=True)
    s=summarize(records);dump(o/'error_summary.json',s);dump(o/'comparisons.json',comparisons(records,s));assert s['groups']['source']['edit_errors']==336 and s['groups']['source']['reference_codepoints']==4446;status='pass'
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),completed_cases=len(records)));raise
finally:
    used=sum(f.stat().st_size for f in o.rglob('*') if f.is_file());dump(o/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,completed_cases=len(records),artifact_bytes=used,model_executions=0,new_corpus_values=0,no_native_or_protected_values=True));assert used<=p['artifact_cap_bytes']
print(dict(status=status,source=s['groups']['source'],predictions=load(o/'comparisons.json')['predictions']))
