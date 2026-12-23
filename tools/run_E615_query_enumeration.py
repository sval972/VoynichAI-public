from pathlib import Path
import sys,gzip,json,time,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.query_key_enumeration import enumerate_query_keys
for n in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E615_'+n+'.json')['bindings'])
check_guard('E615_SOURCE_FREE_QUERY_PREPARATION');p=load('data/metadata/E615_preregistration.json');out=Path('results/E615/v1');(out/'classes').mkdir(exist_ok=False);(out/'lineage_batches').mkdir();models={m['model_id']:m['spec'] for m in load('results/E598/v1/models.json')};start=time.monotonic();cache={};paths=[];batch=[];counts=collections.Counter();processed=0
def flush():
    if not batch:return
    path=out/'lineage_batches'/('batch_'+str(len(paths)).zfill(4)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=processed,registered=284885,classes=len(cache),counts=dict(counts),seconds=time.monotonic()-start));print(dict(processed=processed,classes=len(cache),seconds=time.monotonic()-start),flush=True)
def records():
    with gzip.open('results/E598/v1/queries.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:
            q=json.loads(line);s=models[q['model_id']];yield dict(lineage_kind='E598_QUERY_ONLY_WEAKENING',source_id=q['query_id'],model_id=q['model_id']),dict(unit_inventory=s['unit_inventory'],atom_alphabet=s['atom_alphabet'],max_codeword_length=s['max_codeword_length'],queries=q['constraints'])
    with gzip.open(out/'scale_cases.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:
            q=json.loads(line);yield dict(lineage_kind='SOURCE_FREE_SCALE',source_id=q['case_id']),q['spec']
for lineage,s in records():
    remaining=p['max_seconds']-(time.monotonic()-start)
    if remaining<=0 or Path(p['stop_marker']).exists():break
    normalized=dict(s,queries=[[list(w),raw] for w,raw in sorted({(tuple(w),raw) for w,raw in s['queries']})]);digest=hashlib.sha256(json.dumps(normalized,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if digest not in cache:
        r=enumerate_query_keys(**normalized,max_nodes=p['max_nodes'],max_keys=p['max_keys'],max_seconds=min(p['question_seconds'],remaining));path=out/'classes'/(digest+'.json');dump(path,dict(class_id=digest,spec=normalized,result=r));cache[digest]=r['status']
    batch.append(dict(**lineage,class_id=digest));processed+=1;counts[cache[digest]]+=1
    if len(batch)>=1000:flush()
flush();assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if processed==284885 else 'TIME_CENSORED',processed=processed,registered=284885,classes=len(cache),counts=dict(counts),lineage_batches=paths,seconds=time.monotonic()-start,no_native_queries=True,no_old_OR_or_dictionary_predicate_claim=True))
