from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E614_preregistration.json');verify_bindings(p['bindings'])
for eid in ['E605','E608']:verify_bindings(load('data/metadata/'+eid+'_output_freeze.json')['bindings'])
out=Path('results/E614/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_positive_constraint_extension'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==12
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
def eq(qs):return tuple(sorted({(tuple(word),raw) for word,raw in qs}))
models={m['model_id']:m['spec'] for m in load('results/E605/v1/models.json')};questions=read('results/E605/v1/questions.jsonl.gz');lookup={(q['model_id'],eq(q['positive_queries'])):q['question_id'] for q in questions};assert len(lookup)==512;cases={q['question_id']:dict(question_id=q['question_id'],model_id=q['model_id'],positive_queries=q['positive_queries'],origin_refs=q['origin_refs'],negative_refs=[],variants={}) for q in questions};hashes={};raw_positive=0;raw_negative=0
def hash_cached(path):
    if path not in hashes:hashes[path]=sha(path)
    return hashes[path]
def add(qid,status,witness,ref):
    global raw_positive,raw_negative
    c=cases[qid]
    if status=='IMPOSSIBLE':raw_negative+=1;c['negative_refs'].append(ref)
    elif status=='POSSIBLE':
        raw_positive+=1;bindings=tuple(sorted(map(tuple,witness['bindings'])));assert len(bindings)==len(dict(bindings));row=c['variants'].setdefault(bindings,dict(bindings=[list(v) for v in bindings],source_refs=[]));row['source_refs'].append(ref)
for eid,folder in [('E605','results/E605/v1'),('E608_BASE','results/E608/v1/BASE')]:
    for path in load(folder+'/summary.json')['decision_paths']:
        row=load(path);status=row['result']['status']
        if status not in ['POSSIBLE','IMPOSSIBLE']:continue
        ref=dict(experiment=eid,format='DIRECT_DECISION_JSON',source_path=path,source_sha256=hash_cached(path),source_id=row['question_id'],status=status);assert cases[row['question_id']]['model_id']==row['model_id'];add(row['question_id'],status,row['result']['witness'],ref)
for eid in ['E601','E602']:
    input_path='results/'+eid+'/v1/cases.jsonl.gz';inputs={c['target_id']:c for c in read(input_path)};source_path='results/'+eid+'/v1/all_target_projections_AUDIT_DERIVED.jsonl.gz'
    for row in read(source_path):
        status=row['status'] if eid=='E601' else row['fresh_status']
        if status!='POSSIBLE':continue
        c=inputs[row['target_id']];assert c['original_spec']==models[c['model_id']];qid=lookup[c['model_id'],eq(c['positive_queries'])];ref=dict(experiment=eid,format='ORIGIN_PROJECTION_GZIP',source_path=source_path,source_sha256=hash_cached(source_path),source_id=row['target_id'],status=status,case_input_path=input_path,case_input_sha256=hash_cached(input_path));assert row['positive_certificate'];add(qid,status,row['positive_certificate'],ref)
records=[]
for q in questions:
    c=cases[q['question_id']];assert not (c['negative_refs'] and c['variants']);c['negative_refs'].sort(key=lambda r:(r['experiment'],r['source_path'],r['source_id']));variants=[]
    for key,value in sorted(c.pop('variants').items()):value['source_refs'].sort(key=lambda r:(r['experiment'],r['source_path'],r['source_id']));variants.append(value)
    c['positive_variants']=variants;c['ordinary_evidence_status']='IMPOSSIBLE' if c['negative_refs'] else 'POSSIBLE' if variants else 'UNKNOWN_CENSORED';records.append(c)
best=load('results/E608/v1/ordinary_delayed_reference_comparison_AUDIT_DERIVED.json')['best_status_by_question'];assert all(c['ordinary_evidence_status']==best[c['question_id']] for c in records);savegz(out/'cases.jsonl.gz',records);dump(out/'preparation_summary.json',dict(questions=512,raw_positive_source_refs=raw_positive,raw_negative_source_refs=raw_negative,distinct_positive_key_variants=sum(len(c['positive_variants']) for c in records),ordinary_status_counts=dict(collections.Counter(c['ordinary_evidence_status'] for c in records)),all_ordinary_sources_included=True,no_UD_answer_parsed_for_case_selection=True));paths=[s.as_posix() for s in out.iterdir() if s.is_file()];target=Path('data/metadata/E614_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_constructive_formal_family_inference=True,bindings={s:sha(s) for s in paths},source_file_bindings=hashes,questions=512,fixtures=12));print(load(out/'preparation_summary.json'))
