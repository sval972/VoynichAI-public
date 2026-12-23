"""Parameterized pure jobs for an explicitly conditional supplied reader.

No filesystem or answer access in source construction. Core transducer and
projection are reused unchanged; configuration has no silent defaults.
"""
from copy import deepcopy
from collections import Counter
from src.corpus.supplied_context_lattice import build_lattice,source_projection_summary,match_literal_lattice
from src.statistics.answer_count_projection import project_string
VIEW='LETTER_LITERAL_FOLD_V1'
ROLE='CONDITIONAL_PUBLISHED_BLACK_CAPTION_INSTRUCTION_RELATION'

def validate_job(config,manifest,key):
    for field in ['answer_view','expected_relation_role','expected_key_codes','body_rows']:
        if field not in config:raise ValueError('Missing explicit job parameter: '+field)
    if config['answer_view']!=VIEW or config['expected_relation_role']!=ROLE:raise ValueError('Explicit supported view/relation role required')
    if manifest.get('role')!=ROLE or manifest.get('source_work')!='AUTHENTIC_CIPHER_CONTROL_DEVELOPMENT_ENTIRE_WORK' or manifest.get('not_recovered_key_or_reader_evaluation') is not True:raise ValueError('Conditional development relation manifest required')
    if type(config['expected_key_codes']) is not int or config['expected_key_codes']<=0 or len(key)!=config['expected_key_codes']:raise ValueError('Declared source-key cardinality mismatch')
    if type(config['body_rows']) is not int or config['body_rows']<=0:raise ValueError('Positive declared source row count required')
    return True

def build_source_job(config,key,pairs,cipher_index,should_stop=None):
    if config.get('answer_view')!=VIEW or len(pairs)!=config.get('body_rows'):raise ValueError('Explicit view/count mismatch')
    if cipher_index.get('status')!='COMPLETE' or cipher_index.get('source_role')!='CIPHER_INPUT_DEVELOPMENT':raise ValueError('Complete exposed cipher index required')
    rows=[];unknown=Counter();allcodes=Counter()
    for i,pair in enumerate(pairs):
        if should_stop is not None and should_stop():break
        if pair['pair_role']!='BODY_FORMAT_CORRESPONDENCE_CANDIDATE':raise ValueError('Body candidates only')
        line=cipher_index['lines'][pair['cipher_v1_line_index']]
        if line['line_kind']!='BODY':raise ValueError('Candidate must reference a body line')
        codes=[f['text'] for f in line['candidate_fields']];allcodes.update(codes);unknown.update(c for c in codes if c not in key);lattice=build_lattice(codes,key);summary=source_projection_summary(lattice,lambda s:project_string(s,VIEW));rows.append(dict(row_index=i,parent_pair=deepcopy(pair),cipher_line_index=line['line_index'],cipher_source_bytes=[line['start_byte'],line['end_byte']],cipher_raw_utf8_text=line['raw_utf8_text'],source_fields=deepcopy(line['candidate_fields']),lattice=lattice,source_projected_summary=summary))
    complete=len(rows)==len(pairs)
    return dict(rows=rows,summary=dict(status='COMPLETE' if complete else 'CENSORED',body_rows=len(rows),source_code_types=len(allcodes),source_code_occurrences=sum(allcodes.values()),key_codes=len(key),unknown_source_code_counts=dict(sorted(unknown.items())),source_status_counts=dict(Counter(r['source_projected_summary']['status'] for r in rows)),source_projected_uniqueness=dict(Counter(r['source_projected_summary']['projected_uniqueness'] for r in rows if not r['lattice']['any_reachable_unknown'])),unprocessed_parent_pair_indices=[p['pair_index'] for p in pairs[len(rows):]],source_only_job_no_answer_argument=True))

def evaluate_source_job(config,sources,targets,should_stop=None):
    if config.get('answer_view')!=VIEW or len(sources)!=len(targets) or len(sources)!=config.get('body_rows'):raise ValueError('Exact explicit target/source rows required')
    rows=[]
    for source,answer in zip(sources,targets,strict=True):
        if should_stop is not None and should_stop():break
        if source['row_index']!=answer['row_index'] or source['parent_pair']!=answer['parent_pair']:raise ValueError('Exact pair and row identities required')
        target=answer['answer_views'][VIEW]['projected_text'];result=match_literal_lattice(source['lattice'],target,lambda s:project_string(s,VIEW));ss=source['source_projected_summary'];direct=ss['witness_projected_strings'][0]==target if ss['projected_uniqueness']=='SINGLETON' else None
        if direct is not None and direct!=(result['status']=='SUPPLIED_LITERAL_RELATION_COMPATIBLE'):raise ValueError('Singleton versus matcher inconsistency')
        rows.append(dict(row_index=source['row_index'],parent_pair=deepcopy(source['parent_pair']),answer_view=VIEW,projected_target=target,result=result,source_projected_uniqueness=ss['projected_uniqueness'],source_only_singleton_equals_target=direct))
    complete=len(rows)==len(sources)
    return dict(rows=rows,summary=dict(status='COMPLETE' if complete else 'CENSORED',rows=len(rows),status_counts=dict(Counter(r['result']['status'] for r in rows)),singleton_counts=dict(Counter('EXACT' if r['source_only_singleton_equals_target'] else 'MISMATCH' for r in rows if r['source_only_singleton_equals_target'] is not None)),all_denominator_rows_retained=complete,unprocessed_source_rows=[s['row_index'] for s in sources[len(rows):]],no_source_key_or_rule_changed=True))
