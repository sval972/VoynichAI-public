from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E653_independent_projection import verify_projection
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','source_code_freeze','source_output_freeze']:verify_bindings(load('data/metadata/E653_'+n+'.json')['bindings'])
check_guard('E653_EXTERNAL_MEDICAL_VIEW_PROJECTION');out=Path('results/E653/v1/SOURCE');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and s['halt'] is None;start=time.monotonic();statuses=collections.Counter();dispositions=collections.Counter();full={};N=processed=0
def rows(path):
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:yield json.loads(line)
def add(target,word,raw,span,byte):
    if word not in target:target[word]=[0,set(),span,byte]
    target[word][0]+=1;target[word][1].add(raw)
def verify_vocab(path,vocab):
    expected=[dict(word=w,count=d[0],raw_forms=sorted(d[1]),first_span_index=d[2],first_byte=d[3]) for w,d in sorted(vocab.items())]
    for a,b in zip(rows(path),expected,strict=True):assert a==b
source=(row for row in rows('results/E651/v1/SOURCE/all_spans.jsonl.gz') if row['kind']=='WORD')
for span,record in zip(source,rows(out/'all_word_projection_ledger.jsonl.gz'),strict=True):
    assert record['source_span_index']==span['index'];r=record['projection'];status,word=verify_projection(span['text'],span['start_byte'],r);assert r['source_end_byte']==span['end_byte'];statuses[status]+=1;processed+=1
    for key in ['kept_source_characters','removed_source_characters','unsupported_source_characters']:dispositions[key]+=len(r[key])
    if status=='ACCEPTED':assert record['accepted_sequence_index']==N;add(full,word,span['text'],span['index'],span['start_byte']);N+=1
    else:assert record['accepted_sequence_index'] is None
    if processed%10000==0:assert time.monotonic()-start<600
verify_vocab(out/'full_development_vocabulary.jsonl.gz',full);selected=[i*N//10000 for i in range(10000)] if N>=10000 else [];assert len(selected)==len(set(selected));chosen=set(selected);sample_expected=[];sample_vocab={}
for record in rows(out/'all_word_projection_ledger.jsonl.gz'):
    if record['accepted_sequence_index'] in chosen:
        r=record['projection'];sample_expected.append(dict(accepted_sequence_index=record['accepted_sequence_index'],source_span_index=record['source_span_index'],start_byte=r['source_start_byte'],end_byte=r['source_end_byte'],raw_text=r['raw_text'],word=r['projected_word']));add(sample_vocab,r['projected_word'],r['raw_text'],record['source_span_index'],r['source_start_byte'])
for a,b in zip(rows(out/'systematic10000_tokens.jsonl.gz'),sample_expected,strict=True):assert a==b
assert [r['accepted_sequence_index'] for r in sample_expected]==selected;verify_vocab(out/'systematic10000_vocabulary.jsonl.gz',sample_vocab)
assert processed==s['source_words_processed']==load('results/E651/v1/SOURCE/summary.json')['counts']['WORD'] and s['projection_statuses']==dict(statuses) and s['character_dispositions']==dict(dispositions) and s['full_tokens']==N and s['full_types']==len(full) and s['sample_tokens']==len(selected) and s['sample_types']==len(sample_vocab)
assert s['full_codepoints']==sorted({ord(c) for w in full for c in w}) and s['sample_codepoints']==sorted({ord(c) for w in sample_vocab for c in w}) and s['full_normalization_collision_types']==sum(len(d[1])>1 for d in full.values()) and not s['active_fitting_dictionary_changed']
assert s['source_role']=='EXTERNAL_DEVELOPMENT_ENTIRE_WORK' and s['sample_status']==('READY' if N>=10000 else 'NOT_READY_INSUFFICIENT_ACCEPTED_TOKENS') and time.monotonic()-start<600
dump(out/'independent_source_projection_audit.json',dict(status='pass_all_source_projection_ledgers_and_fixed_systematic_sample',all_complete=True,source_words=processed,full_tokens=N,full_types=len(full),sample_tokens=len(selected),sample_types=len(sample_vocab),fixtures=10,qualification_strings=1000,no_adapter_or_existing_normalizer_import=True,active_fitting_dictionary_changed=False,seconds=time.monotonic()-start));print(dict(status='AUDITED_SOURCE_VIEW',full_types=len(full),sample_types=len(sample_vocab)))
