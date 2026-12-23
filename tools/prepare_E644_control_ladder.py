from pathlib import Path
import sys,random,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.control_complexity_ladder import make_ladder_control
p=load('data/metadata/E644_preregistration.json');code=load('data/metadata/E644_preparation_code_freeze.json');verify_bindings(p['bindings']);verify_bindings(code['bindings']);out=Path('results/E644/v1/INPUT');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(code['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==66
templates={m['model_id']:m for m in load('results/E631/v1/models.json')};oldtruth={t['model_id']:t for t in load('results/E631/v1/control_truth_AUDIT_ONLY.json')};lexica=load('results/E590/v1/lexica.json');contexts=[];recipes=[]
for i,(mid,view) in enumerate(zip(p['templates'],p['view_order'])):
    m=templates[mid];s=m['spec'];t=oldtruth[mid];lex=lexica[view];assert m['view']==view and len(s['atom_alphabet'])==59 and all(len(v)==1 for u,v in t['actual_key']);assert all(s[k]==lex[k] for k in ['unit_inventory','plaintext_words']);wordmap=dict(zip(lex['words'],lex['plaintext_words']));selected=[wordmap[word] for word in t['words']];support=collections.Counter(u for word in selected for u in set(word));eligible=[u for u in s['unit_inventory'] if support[u]>=2];rng=random.Random(p['seed']+i);order=rng.sample(eligible,8);remaining=[u for u in s['unit_inventory'] if u not in order];head,*tails=rng.sample(remaining,9);contexts.append(dict(template=s,selected=selected,strings=t['words'],expanded_order=order,head_unit=head,tail_units=tails,view=view,template_id=mid));recipes.append(dict(template_id=mid,view=view,seed=p['seed']+i,eligible_units=eligible,expanded_order=order,head_unit=head,tail_units=tails))
models=[];truth=[]
for k in p['expansion_sizes']:
    for style in p['styles']:
        for c in contexts:
            s,t=make_ladder_control(c['template'],c['selected'],c['expanded_order'],c['head_unit'],c['tail_units'],k,style);cid='L'+str(len(models)).zfill(4);models.append(dict(case_id=cid,spec=s));truth.append(dict(case_id=cid,template_id=c['template_id'],view=c['view'],original_word_strings=c['strings'],**t))
assert len(models)==len(truth)==32;savegz(out/'models_without_answers.jsonl.gz',models);dump(out/'control_truth_AUDIT_ONLY.json',truth);dump(out/'generation_manifest_AUDIT_ONLY.json',dict(recipes=recipes,case_ids=[m['case_id'] for m in models],root_construction_exposure_disclosed=True,fresh_input_fields=['case_id','spec']));dump(out/'summary.json',dict(status='GENERATED_PENDING_INDEPENDENT_AUDIT',models=32,groups_each=42,fixtures=66,alphabet_size=59,no_native_length_information_or_search=True))
