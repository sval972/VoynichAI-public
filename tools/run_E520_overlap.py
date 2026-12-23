from pathlib import Path
from collections import defaultdict
import sys,json,gzip,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.context_overlap import shared_windows
from src.corpus.seedling_reference import reference_views
p=load('data/metadata/E520_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E520/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_context_overlap'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
external=[];refused=[]
for r in load('results/E519/v1/external_segment_coverage.json'):
 if r['status']!='FULL_LITERAL_COVERAGE':refused.append(r['segment_index']);continue
 words=[c['output'] for c in r['word_checks']]
 external.append(dict(segment_index=r['segment_index'],source_segment=r['source_segment'],converted_literal_context=r['converted_Deva_context'],words=words,scoring_text=' '.join(words),view=p['view']))
assert len(external)==517;dump(o/'external_scoring_segments.json',external)
record=next(json.loads(line) for line in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines() if json.loads(line)['name']=='udhr-san.txt');text=record['reference_decoding']['REFERENCE_TRAIN']['text'];reference=[];dispositions=[];all_words=[]
for line_index,line in enumerate(text.splitlines(keepends=True)):
 words=reference_views(line)[0]['LETTER_RUN_NFC_LOWER'];indices=list(range(len(all_words),len(all_words)+len(words)));all_words.extend(words);marker=line.rstrip('\r\n')=='[missing?]'
 row=dict(line_index=line_index,literal_source_line=line,words=words,source_word_indices=indices,disposition='UNCERTAINTY_MARKER_BOUNDARY' if marker else 'SCORING_SEGMENT' if words else 'NO_WORDS_BOUNDARY')
 dispositions.append(row)
 if words and not marker:reference.append(dict(**row,scoring_text=' '.join(words),view='LEGACY_LETTER_RUN_SINGLE_SPACE_V1',parity='UNESTABLISHED'))
assert all_words==load('results/E498/v1/case_0.json')['input']['actual_plaintext'];assert [i for r in dispositions if r['disposition']=='UNCERTAINTY_MARKER_BOUNDARY' for i in r['source_word_indices']]==[500,521,540,679]
dump(o/'legacy_scoring_segments.json',reference);dump(o/'legacy_all_line_dispositions.json',dispositions)
a=[(r['segment_index'],r['words']) for r in external];b=[(r['line_index'],r['words']) for r in reference];overlap={str(w):shared_windows(a,b,w) for w in p['widths']};dump(o/'exact_cross_source_windows.json',overlap)
groups=defaultdict(list)
for r in external:groups[tuple(r['words'])].append(dict(segment_index=r['segment_index'],case=r['source_segment']['case'],group_id=r['source_segment']['group_id']))
duplicates=[dict(words=list(k),occurrences=v,cross_role_group=len({str(x['group_id']) for x in v})>1) for k,v in sorted(groups.items()) if len(v)>1];dump(o/'exact_external_duplicate_segments.json',duplicates)
summary=dict(status='pass_execution',external_segments=517,external_words=sum(len(r['words']) for r in external),external_refused_original_segments=refused,legacy_scoring_segments=len(reference),legacy_scoring_words=sum(len(r['words']) for r in reference),legacy_uncertainty_words=4,legacy_all_words=718,shared_distinct_windows={k:len(v) for k,v in overlap.items()},duplicate_external_sequences=len(duplicates),cross_group_duplicate_sequences=sum(r['cross_role_group'] for r in duplicates),independence='NOT_CERTIFIED',parity='UNESTABLISHED',body_seconds=time.monotonic()-start,no_scores=True);assert summary['body_seconds']<120;dump(o/'summary.json',summary);print(summary,flush=True)
