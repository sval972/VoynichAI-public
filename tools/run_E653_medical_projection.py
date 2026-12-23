from pathlib import Path
import sys,time,gzip,io,json,collections,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.source_view_projection import project_ar_letters
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','source_code_freeze']:verify_bindings(load('data/metadata/E653_'+n+'.json')['bindings'])
check_guard('E653_INDEPENDENT_VIEW_QUALIFICATION_AUDIT');p=load('data/metadata/E653_preregistration.json');out=Path('results/E653/v1/SOURCE');out.mkdir(exist_ok=False);ledger=out/'all_word_projection_ledger.jsonl.gz';start=time.monotonic();statuses=collections.Counter();dispositions=collections.Counter();full={};N=processed=0;halt=None
def rows(path):
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:yield json.loads(line)
def add(vocab,word,raw,span_index,byte):
    if word not in vocab:vocab[word]=dict(count=0,raw_forms=set(),first_span_index=span_index,first_byte=byte)
    vocab[word]['count']+=1;vocab[word]['raw_forms'].add(raw)
def inventory(vocab):return [dict(word=w,count=d['count'],raw_forms=sorted(d['raw_forms']),first_span_index=d['first_span_index'],first_byte=d['first_byte']) for w,d in sorted(vocab.items())]
with ledger.open('xb') as f,gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as g,io.TextIOWrapper(g,encoding='utf8',newline='\n') as writer:
    for span in rows('results/E651/v1/SOURCE/all_spans.jsonl.gz'):
        if span['kind']!='WORD':continue
        r=project_ar_letters(span['text'],span['start_byte']);assert r['source_end_byte']==span['end_byte'];accepted=r['status']=='ACCEPTED';record=dict(source_span_index=span['index'],accepted_sequence_index=N if accepted else None,projection=r);writer.write(json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n');processed+=1;statuses[r['status']]+=1
        for key in ['kept_source_characters','removed_source_characters','unsupported_source_characters']:dispositions[key]+=len(r[key])
        if accepted:add(full,r['projected_word'],r['raw_text'],span['index'],span['start_byte']);N+=1
        if processed%10000==0:
            writer.flush();dump(out/'progress.json',dict(source_words=processed,accepted=N,seconds=time.monotonic()-start,partial_not_complete=True))
            if time.monotonic()-start>=p['phase_seconds']:halt='PHASE_TIME_CAP'
            elif f.tell()>=p['max_artifact_bytes']:halt='ARTIFACT_CAP'
            elif Path(p['stop_marker']).exists():halt='USER_STOP_MARKER'
            if halt:break
source_words=load('results/E651/v1/SOURCE/summary.json')['counts']['WORD'];complete=not halt and processed==source_words
if complete:
    savegz(out/'full_development_vocabulary.jsonl.gz',inventory(full));sample=[];sample_vocab={};width=p['sample_tokens'];selected={i*N//width for i in range(width)} if N>=width else set()
    for record in rows(ledger):
        if record['accepted_sequence_index'] in selected:
            r=record['projection'];sample.append(dict(accepted_sequence_index=record['accepted_sequence_index'],source_span_index=record['source_span_index'],start_byte=r['source_start_byte'],end_byte=r['source_end_byte'],raw_text=r['raw_text'],word=r['projected_word']));add(sample_vocab,r['projected_word'],r['raw_text'],record['source_span_index'],r['source_start_byte'])
    savegz(out/'systematic10000_tokens.jsonl.gz',sample);savegz(out/'systematic10000_vocabulary.jsonl.gz',inventory(sample_vocab));assert len(sample)==(width if N>=width else 0)
    info=dict(full_tokens=N,full_types=len(full),sample_status='READY' if N>=width else 'NOT_READY_INSUFFICIENT_ACCEPTED_TOKENS',sample_tokens=len(sample),sample_types=len(sample_vocab),full_codepoints=sorted({ord(c) for w in full for c in w}),sample_codepoints=sorted({ord(c) for w in sample_vocab for c in w}),full_normalization_collision_types=sum(len(d['raw_forms'])>1 for d in full.values()))
else:info=dict(full_tokens=None,full_types=None,sample_status='NOT_RUN_SOURCE_CENSORED')
assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if complete else 'CENSORED',halt=halt,source_words_processed=processed,projection_statuses=dict(statuses),character_dispositions=dict(dispositions),**info,source_role='EXTERNAL_DEVELOPMENT_ENTIRE_WORK',views=['MED_AR_LETTERS_FULL_V1','MED_AR_LETTERS_SYSTEMATIC10000_V1'],sample_rule=p['sample_rule'],old_token_transform_reused=True,new_E651_word_boundaries_explicit=True,active_fitting_dictionary_changed=False,unicode_version=unicodedata.unidata_version,seconds=time.monotonic()-start));print(dict(status='COMPLETE' if complete else 'CENSORED',processed=processed,**info))
