from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E520_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E520_output_binding_v1.json')['bindings']);o=Path('results/E520/v1');a=load(o/'external_scoring_segments.json');b=load(o/'legacy_scoring_segments.json');source=load('results/E519/v1/external_segment_coverage.json');assert len(a)==517
for r in a:
 s=source[r['segment_index']];assert s['status']=='FULL_LITERAL_COVERAGE' and r['words']==[c['output'] for c in s['word_checks']] and r['scoring_text']==' '.join(r['words']) and r['source_segment']==s['source_segment']
dis=load(o/'legacy_all_line_dispositions.json');actual=load('results/E498/v1/case_0.json')['input']['actual_plaintext'];flat=[]
for r in dis:
 assert r['source_word_indices']==list(range(len(flat),len(flat)+len(r['words'])));flat+=r['words']
assert flat==actual and [i for r in dis if r['disposition']=='UNCERTAINTY_MARKER_BOUNDARY' for i in r['source_word_indices']]==[500,521,540,679]
assert b==[dict(**r,scoring_text=' '.join(r['words']),view='LEGACY_LETTER_RUN_SINGLE_SPACE_V1',parity='UNESTABLISHED') for r in dis if r['disposition']=='SCORING_SEGMENT']
saved=load(o/'exact_cross_source_windows.json');counts={}
for width in [1,3,5]:
 maps=[]
 for rows,idkey in [(a,'segment_index'),(b,'line_index')]:
  ix=defaultdict(list)
  for r in rows:
   for end in range(width,len(r['words'])+1):ix[tuple(r['words'][end-width:end])].append([r[idkey],end-width])
  maps.append(ix)
 common=sorted(set(maps[0]).intersection(maps[1]));expected=[dict(words=list(k),left=maps[0][k],right=maps[1][k]) for k in common];assert expected==saved[str(width)];counts[str(width)]=len(common)
seq=defaultdict(list)
for r in a:seq[tuple(r['words'])].append(dict(segment_index=r['segment_index'],case=r['source_segment']['case'],group_id=r['source_segment']['group_id']))
expected=[dict(words=list(k),occurrences=v,cross_role_group=len({str(x['group_id']) for x in v})>1) for k,v in sorted(seq.items()) if len(v)>1];assert expected==load(o/'exact_external_duplicate_segments.json')
dump(o/'independent_window_audit.json',dict(status='pass',widths_checked=counts,all_occurrence_positions_checked=True,external_segments=517,legacy_all_positions=718,uncertainty_positions=4,independence_not_certified=True,no_scores=True))
