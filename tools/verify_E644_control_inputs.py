"""Independent recipe/literal/decodability audit; no generator import."""
from pathlib import Path
import sys,random,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,ud
for n in ['preregistration','preparation_code_freeze','input_freeze']:verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
check_guard('E644_SYNTHETIC_CONTROL_GENERATION');p=load('data/metadata/E644_preregistration.json');out=Path('results/E644/v1/INPUT');models=read(out/'models_without_answers.jsonl.gz');truth=load(out/'control_truth_AUDIT_ONLY.json');manifest=load(out/'generation_manifest_AUDIT_ONLY.json');templates={m['model_id']:m for m in load('results/E631/v1/models.json')};oldtruth={t['model_id']:t for t in load('results/E631/v1/control_truth_AUDIT_ONLY.json')};lexica=load('results/E590/v1/lexica.json');recipes={r['view']:r for r in manifest['recipes']};expected_order=[(k,style,view) for k in p['expansion_sizes'] for style in p['styles'] for view in p['view_order']];counts=collections.Counter();previous={}
for m,t,(k,style,view) in zip(models,truth,expected_order):
    assert m['case_id']==t['case_id'] and (t['k'],t['style'],t['view'])==(k,style,view);s=m['spec'];base=templates[t['template_id']]['spec'];lex=lexica[view];assert all(s[field]==base[field] for field in ['unit_inventory','atom_alphabet','plaintext_words']) and s['max_codeword_length']==2 and len(s['atom_alphabet'])==59;units=s['unit_inventory'];atoms=s['atom_alphabet'];position={u:i for i,u in enumerate(units)};wordmap=dict(zip(lex['words'],lex['plaintext_words']));selected=[wordmap[word] for word in oldtruth[t['template_id']]['words']];assert t['intended_words']==selected and t['original_word_strings']==oldtruth[t['template_id']]['words']
    r=recipes[view];support=collections.Counter(u for word in selected for u in set(word));eligible=[u for u in units if support[u]>=2];rng=random.Random(p['seed']+p['view_order'].index(view));order=rng.sample(eligible,8);head,*tails=rng.sample([u for u in units if u not in order],9);assert r['expanded_order']==t['expanded_order']==order and r['head_unit']==t['head_unit']==head and r['tail_units']==t['tail_units']==tails and t['expanded_units']==order[:k]
    key=dict(t['actual_key']);assert set(key)==set(units) and len(key)==len(t['actual_key'])==len(set(key.values())) and t['unit_lengths']==[len(key[u]) for u in units]
    for u in units:
        expected=atoms[position[u]]
        if u in order[:k]:expected=atoms[len(units)]+atoms[position[u]] if style=='PREFIX_MARKER_UD' else atoms[position[head]]+atoms[position[tails[order.index(u)]]]
        assert key[u]==expected
    prior=previous.get((view,style))
    if prior is not None:assert all(key[u]==value for u,value in prior.items() if len(value)==2 or u not in order[:k])
    previous[view,style]=key
    assert len(s['observed_option_groups'])==42 and collections.Counter(map(len,s['observed_option_groups']))=={1:6,2:36}
    for word,raw,group,oldgroup in zip(selected,t['true_raws'],s['observed_option_groups'],base['observed_option_groups']):
        assert word in s['plaintext_words'] and ''.join(key[u] for u in word)==raw==group[0] and len(group)==len(oldgroup) and 1<=len(raw)<=64
        if len(group)==2:assert group[1]==(atoms[0] if raw[0]!=atoms[0] else atoms[1])+raw[1:]
    decoded=ud(list(key.values()));assert decoded==(style=='PREFIX_MARKER_UD')==t['global_teacher_UD_expected'];counts['UD' if decoded else 'NONUD']+=1
    if not decoded:
        for i,u in enumerate(order[:k]):assert key[u]==key[head]+key[tails[i]] and u not in [head,tails[i]]
assert len(models)==len(truth)==len(expected_order)==32 and dict(counts)=={'UD':16,'NONUD':16} and 'Ran 66 tests' in (out/'fixtures.txt').read_text(encoding='utf8');dump(out/'independent_input_audit.json',dict(status='pass_all_known_positive_nested_recipes_and_UD_classes',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,models=32,fixtures=66,teacher_counts=dict(counts),all_true_equations=1344,no_generator_import=True,no_native_text=True,root_prior_construction_exposure_disclosed=True));print(dict(status='AUDITED_LADDER_INPUTS',models=32,teacher_counts=dict(counts)))
