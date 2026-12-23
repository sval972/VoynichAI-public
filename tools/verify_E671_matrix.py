from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E660_independent_powers import edge,verify_feature_matching,verify_feature_coverage
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E671_'+n+'.json')['bindings'])
check_guard('E671_LOCAL_STRUCTURAL_MATRIX');out=Path('results/E671/v1/ANALYSIS');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['questions']==432
native=list(read('results/E671/v1/INPUT/native_types.jsonl.gz'));cells={};counts=collections.Counter();byfamily=collections.Counter();unsupported=[]
for path,q in zip(s['question_paths'],load('results/E671/v1/INPUT/questions.json'),strict=True):
    c=load(path);assert c['question']==q;r=c['result'];th={tuple(x['feature']):x['types'] for x in q['target_feature_counts']};sh={tuple(x['feature']):x['types'] for x in q['source_feature_counts']}
    if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS':verify_feature_coverage(th,sh,q['L'],r)
    else:verify_feature_matching(th,sh,q['L'],q['family'],r)
    noedge={t for t in th if not any(edge(t,u,q['L'],q['family']) for u in sh)}
    members=[dict(word=x['word'],feature=[x[q['representation']+'_power']['length'],x[q['representation']+'_power']['maximal_exponent']],E670_type_index=x['E670_type_index']) for x in native if x['cohort']==q['cohort'] and x['source_id']==q['source_id'] and (x[q['representation']+'_power']['length'],x[q['representation']+'_power']['maximal_exponent']) in noedge]
    assert members==c['no_feature_neighbor_word_types'] and c['unsupported_is_not_error_or_exception_label'];counts[r['status']]+=1;byfamily[q['cohort'],q['family'],r['status']]+=1
    cells[q['cohort'],q['source_id'],q['representation'],q['vocabulary_view'],q['L'],q['family']]=r
    if members:unsupported.append(dict(question_id=q['question_id'],word_types=members))
for (cohort,source,rep,vocab,L,family),r in cells.items():
    if rep=='EVA_CODEPOINT':assert r==cells[cohort,'IT' if source=='ZL' else 'ZL',rep,vocab,L,family]
    if cohort=='CONSERVATIVE_P0P1_LOCAL':
        larger=cells['CONSERVATIVE_P0P1_EDGE_SENSITIVITY',source,rep,vocab,L,family]
        if family=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS':assert r['unsupported_target_types']<=larger['unsupported_target_types']
        else:assert r['target_types']-r['maximum_matched_types']<=larger['target_types']-larger['maximum_matched_types']
assert dict(counts)==s['counts']
dump(out/'independent_audit.json',dict(all_complete=True,questions=432,counts=dict(counts),by_cohort_family_status=[dict(cohort=k[0],family=k[1],status=k[2],count=v) for k,v in sorted(byfamily.items())],P1='PASS',P2='PASS',P3='PASS',no_matching_producer_import=True,original_full_corpus_exclusions_not_reversed=True));dump(out/'unsupported_word_memberships.json',unsupported);print(dict(counts=dict(counts)))
