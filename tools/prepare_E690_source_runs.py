from pathlib import Path
from collections import Counter
import sys,gzip,json,time,unicodedata,hashlib
sys.path.insert(0,str(Path.cwd()))
from src.corpus.whitespace_word_runs import word_runs
from src.statistics.boundary_window_features import feature_keys
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze']:verify_bindings(load('data/metadata/E690_'+n+'.json')['bindings'])
cfg=load('data/metadata/E690_preregistration.json');assert load('results/E690/v1/QUALIFICATION/summary.json')['all_complete'];blob=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();oldsum=load('results/E651/v1/SOURCE/summary.json');assert hashlib.sha256(blob).hexdigest()==oldsum['source_sha256'];out=Path('results/E690/v1/INPUT');out.mkdir(exist_ok=False);start=time.monotonic();stats=Counter();cursor=0;lastindex=-1
def rows(path):
    with gzip.open(path,'rt',encoding='utf8') as handle:
        for s in handle:yield json.loads(s)
projection=iter(rows('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz'))
def verified_spans():
    global cursor,lastindex
    for s in rows('results/E651/v1/SOURCE/all_spans.jsonl.gz'):
        assert s['index']==lastindex+1 and s['start_byte']==cursor and blob[s['start_byte']:s['end_byte']].decode()==s['text'];cursor=s['end_byte'];lastindex=s['index'];stats['source_spans_read']+=1
        if s['kind']=='WORD':
            r=next(projection);p=r['projection'];assert r['source_span_index']==s['index'] and p['status']=='ACCEPTED' and p['raw_text']==p['projected_word']==s['text'] and p['source_start_byte']==s['start_byte'] and p['source_end_byte']==s['end_byte'];assert all(unicodedata.category(c).startswith('L') for c in s['text']);stats['source_words_verified']+=1
        yield s
    assert cursor==len(blob);assert next(projection,None) is None
stop=None;run_count=word_count=gap_count=chars=0
with gzip.GzipFile(filename=str(out/'all_literal_word_runs.jsonl.gz'),mode='xb',mtime=0) as handle:
    for run in word_runs(verified_spans()):
        handle.write((json.dumps(run,ensure_ascii=False,separators=(',',':'))+'\n').encode());handle.flush();run_count+=1;word_count+=len(run['words']);gap_count+=len(run['gaps']);chars+=len(run['joined_text'])
        if Path(cfg['stop_marker']).exists():stop='STOP_MARKER';break
        if time.monotonic()-start>=cfg['phase_seconds']:stop='TIME_LIMIT';break
        if handle.tell()>=cfg['max_artifact_bytes']:stop='ARTIFACT_LIMIT';break
assert stop or word_count==oldsum['counts']['WORD']==363618
allroles=read('results/E689/v1/INPUT/all_role_questions.jsonl.gz');roles=[r for r in allroles if r['vocabulary_view']==cfg['vocabulary_view']];features=sorted({key for r in roles for key in feature_keys(r['parameters'])});ids={key:i for i,key in enumerate(features)};mapping=[dict(role_question_id=r['role_question_id'],word_question_id=r['word_question_id'],parameters=r['parameters'],feature_ids=[ids[k] for k in feature_keys(r['parameters'])],all_null_empty_only=not feature_keys(r['parameters'])) for r in roles];words=[w for w in load('results/E689/v1/INPUT/all_word_union_questions.json') if w['vocabulary_view']==cfg['vocabulary_view']];dump(out/'feature_grid.json',[dict(feature_id=i,key=list(key),window_length=key[1]*key[2]) for i,key in enumerate(features)]);dump(out/'frozen_role_feature_mapping.json',mapping);dump(out/'frozen_medical_word_questions.json',words);dump(out/'summary.json',dict(status='COMPLETE' if stop is None else 'CENSORED',stop_reason=stop,source_raw_sha256=hashlib.sha256(blob).hexdigest(),source_bytes=len(blob),source_runs=run_count,retained_word_occurrences=word_count,retained_word_characters=chars,joined_horizontal_gaps=gap_count,source_cursor=cursor,**dict(stats),features=len(features),window_lengths=sorted({key[1]*key[2] for key in features}),fixed_medical_word_questions=len(words),seconds=time.monotonic()-start,unchanged_literal_word_projection_verified=True));print(load(out/'summary.json'))
