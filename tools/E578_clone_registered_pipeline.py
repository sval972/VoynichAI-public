from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
records=[]
for old,new in [('tools/run_E574_known.py','tools/run_E578_known.py'),('tools/freeze_E574_known.py','tools/freeze_E578_known.py'),('tools/verify_E574_known.py','tools/verify_E578_known.py')]:
    original=Path(old).read_text(encoding='utf8');text=original.replace('E574','E578');changes=['experiment paths and guard tags only']
    if 'verify_' in new:
        start=text.index('chosen=[];seen=set()');end=text.index("assert chosen==selection['selection']",start)
        text=text[:start]+'''frozen=load('results/E577/v1/prospective_candidate.json')['candidate'];assert frozen['max_units']==3
chosen=[dict(source_occurrence_index=row['index'],literal_word=source[row['index']],units=group(source[row['index']])) for row in frozen['selected_rows']]
assert all(row['literal_word']==source[row['index']] and row['units']==group(source[row['index']]) for row in frozen['selected_rows'])
'''+text[end:]
        text=text.replace('from src.statistics.codeword_decodability import remainder_decision','from src.statistics.codeword_decodability import remainder_decision\nfrom src.statistics.lexical_unit_automorphisms import automorphisms')
        text=text.replace("actual=dict(t['actual_key']);assert list(actual)==unit_ids", "actual=dict(t['actual_key']);assert t['actual_key']==load('results/E574/v1/audit_truth.json')[i]['actual_key'];assert list(actual)==unit_ids")
        extra='''for audited in audits:
    spec=inputs[audited['case_id']];auto=automorphisms(spec['plaintext_words'],spec['unit_inventory']);assert auto['status']=='COMPLETE'
    words=list(map(tuple,spec['plaintext_words']));actions=set()
    for pairs in auto['automorphisms']:
        permutation=dict(pairs);actions.add(tuple(words.index(tuple(permutation[u] for u in word)) for word in words))
    expected=2 if spec['arm']=='THREE_WORD_LEXICON' else 1
    assert len(auto['automorphisms'])==expected and len(actions)==1
    audited.update(automorphism_count=expected,distinct_lexical_actions=1)
'''
        text=text.replace('growth=[]',extra+'growth=[]');changes+=['independent source grouping at previously frozen E577 indices','exact reused codebook identity check','qualified automorphism counts and word-action checks']
    target=Path(new);assert not target.exists();target.write_text(text,encoding='utf8');records.append(dict(source=old,source_sha256=sha(old),new=new,new_sha256=sha(new),changes=changes))
target=Path('data/metadata/E578_pipeline_reuse.json');assert not target.exists();dump(target,dict(records=records,production_inference_and_query_bodies_unchanged=True,all_prior_sources_preserved=True))
