from pathlib import Path
from datetime import datetime,timezone
import sys,time,gzip,io,json,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.lossless_external_index import index_source
from src.corpus.external_index_summary import IndexSummary
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','source_code_freeze']:verify_bindings(load('data/metadata/E651_'+n+'.json')['bindings'])
check_guard('E651_INDEPENDENT_INDEX_QUALIFICATION_AUDIT');p=load('data/metadata/E651_preregistration.json');role=load('data/metadata/E651_external_work_role.json');assert role['role']=='EXTERNAL_DEVELOPMENT_ENTIRE_WORK' and not role['active_fitting_dictionary']
c=load('data/metadata/LR077_external_medical_candidate.json');blob=Path(c['source_file']).read_bytes();offset=load('results/LR077/v1/source_frame.json')['body_start_byte_offset'];out=Path('results/E651/v1/SOURCE');out.mkdir(exist_ok=False);target=out/'all_spans.jsonl.gz';stats=IndexSummary();start=time.monotonic();halt=None;last_end=0
with target.open('xb') as f,gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as g,io.TextIOWrapper(g,encoding='utf8',newline='\n') as writer:
    for row in index_source(blob,offset):
        writer.write(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n');stats.add(row);last_end=row['end_byte']
        if stats.n%10000==0:
            writer.flush();dump(out/'progress.json',dict(spans=stats.n,through_original_byte=last_end,seconds=time.monotonic()-start,partial_not_complete=True))
            if time.monotonic()-start>=p['phase_seconds']:halt='PHASE_TIME_CAP'
            elif stats.n>=p['max_spans']:halt='SPAN_CAP'
            elif f.tell()>=p['max_artifact_bytes']:halt='ARTIFACT_CAP'
            elif Path(p['stop_marker']).exists():halt='USER_STOP_MARKER'
            if halt:break
complete=not halt and last_end==len(blob)
if complete:
    result=stats.result(blob);words=result.pop('word_types');savegz(out/'exact_development_word_types.jsonl.gz',words);codepoints={k:result.pop(k) for k in ['body_codepoints','word_codepoints']};dump(out/'codepoint_inventories.json',codepoints);result['word_type_count']=len(words)
else:result=dict(spans=stats.n,through_original_byte=last_end,no_complete_word_inventory=True)
assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if complete else 'CENSORED',halt=halt,source_file=c['source_file'],body_start_byte=offset,role=role['role'],fitting_dictionary_changed=False,python_version=sys.version,unicode_version=unicodedata.unidata_version,**result,seconds=time.monotonic()-start))
exposure=Path('data/metadata/E651_source_index_exposure.json');assert not exposure.exists();dump(exposure,dict(utc=datetime.now(timezone.utc).isoformat(),source_sha256=c['source_sha256'],work_uri=role['work_uri'],role=role['role'],status='FULL_SOURCE_DEVELOPMENT_INDEX' if complete else 'PARTIAL_SOURCE_INDEX',all_body_lexically_indexed=complete,not_validation_or_final=True,existing_native_or_source_fitting_dictionaries_changed=False))
print(dict(status='COMPLETE' if complete else 'CENSORED',spans=stats.n,word_types=result.get('word_type_count')))
