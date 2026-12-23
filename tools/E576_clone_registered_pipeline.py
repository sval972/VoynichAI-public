"""Create disclosed new pipeline copies; preserve every E574 source byte."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
records=[]
for old,new in [('tools/run_E574_known.py','tools/run_E576_known.py'),('tools/freeze_E574_known.py','tools/freeze_E576_known.py'),('tools/verify_E574_known.py','tools/verify_E576_known.py')]:
    source=Path(old).read_text(encoding='utf8');text=source.replace('E574','E576');changes=['experiment paths and guard tags E574 -> E576']
    if 'verify_' in new:
        before='''chosen=[];seen=set()
for i,w in enumerate(source):
    units=group(w)
    if w not in seen and len(units)==2 and all(unicodedata.category(u[0]).startswith('L') for u in units):seen.add(w);chosen.append(dict(source_occurrence_index=i,literal_word=w,units=units))
    if len(chosen)==4:break
'''
        after='''eligible=[];seen=set()
for i,w in enumerate(source):
    units=group(w)
    if w not in seen and len(units)==2 and all(unicodedata.category(u[0]).startswith('L') for u in units):seen.add(w);eligible.append(dict(source_occurrence_index=i,literal_word=w,units=units))
chosen=[eligible[0]]
while len(chosen)<4:
    current={u for row in chosen for u in row['units']}
    candidate=next((row for row in eligible if row not in chosen and set(row['units'])&current),None)
    assert candidate is not None
    chosen.append(candidate)
'''
        assert before in text;text=text.replace(before,after)
        text=text.replace('from src.statistics.codeword_decodability import remainder_decision','from src.statistics.codeword_decodability import remainder_decision\nfrom src.statistics.lexical_unit_automorphisms import automorphisms')
        needle="for row in load(out/'summary.json')['rows']:"
        assert needle in text
        text=text.replace("actual=dict(t['actual_key']);assert list(actual)==unit_ids", "actual=dict(t['actual_key']);assert t['actual_key']==load('results/E574/v1/audit_truth.json')[i]['actual_key'];assert list(actual)==unit_ids")
        extra='''for audited in audits:
    spec=inputs[audited['case_id']];auto=automorphisms(spec['plaintext_words'],spec['unit_inventory']);assert auto['status']=='COMPLETE'
    words=list(map(tuple,spec['plaintext_words']));actions=set()
    for permutation in auto['automorphisms']:
        perm=dict(permutation);actions.add(tuple(words.index(tuple(perm[u] for u in w)) for w in words))
    active={u for w in words for u in w};unused=8-len(active);assert len(auto['automorphisms'])==len(actions)*math.factorial(unused)
    audited.update(automorphism_count=len(auto['automorphisms']),distinct_lexical_actions=len(actions),unused_slots=unused,unused_slot_permutation_factor=math.factorial(unused))
assert selection['synthetic_unused_slots']==list(range(len(labels),8))
'''
        assert 'growth=[]' in text;text=text.replace('growth=[]',extra+'growth=[]')
        changes+=['independent prospective connected selection reconstruction','exact reused codebook identity check','qualified lexical automorphism/unused-slot summary']
    target=Path(new);assert not target.exists();target.write_text(text,encoding='utf8');records.append(dict(source=old,source_sha256=sha(old),new=new,new_sha256=sha(new),changes=changes))
target=Path('data/metadata/E576_pipeline_reuse.json');assert not target.exists();dump(target,dict(records=records,production_inference_and_query_bodies_unchanged=True,all_E574_sources_preserved=True))
