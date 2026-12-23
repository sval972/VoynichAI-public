from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.native_option_route_adapter import append_route_groups
from src.statistics.positive_option_capacity_adapter import option_signature,reduce_options
p=load('data/metadata/E601_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E601/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_native_option_route_adapter'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==7
for name,count in [('E598',279885),('E600',9489)]:assert load(f'results/{name}/retention_validation.json')['questions']==count
assert load('results/E599/retention_validation.json')['all_routes_complete'];models={m['model_id']:m for m in load('results/E590/v1/models.json')};lexica=load('results/E590/v1/lexica.json');alphabets=load('results/E590/v1/alphabets.json');cells=[r for r in load('results/E590/v1/native_cells.json') if r['max_codeword_length']==2];by_mid={r['model_id']:r for r in cells};teachers=load('results/E590/v1/control_truth_AUDIT_ONLY.json');selected=load('results/E599/v1/selection.json')['selected_words'];routes={(r['source'],r['word']):r for r in load('results/E599/v1/source_option_routes.json')};cases=[];classes={};audit=[]
def add(kind,mid,groups,queries,cell=None,must=False,evidence=None):
    i=models[mid]['identity'];lex=lexica[i['view']];a=alphabets[i['source']];spec=dict(plaintext_words=lex['plaintext_words'],observed_option_groups=groups,unit_inventory=lex['unit_inventory'],atom_alphabet=a['atom_alphabet'],max_codeword_length=i['max_codeword_length']);sig=option_signature(spec,queries);red=reduce_options(spec,queries);assert red['status']=='EQUIVALENT_POSITIVE_OPTION_EXISTENCE' and red['auxiliary_domain']<=4096;tid='T'+str(len(cases)).zfill(4);cases.append(dict(target_id=tid,kind=kind,model_id=mid,identity=i,source_cell=cell,original_spec=spec,positive_queries=queries,auxiliary_alphabet=red['auxiliary_model']['atom_alphabet'],original_domain=red['original_domain'],auxiliary_domain=red['auxiliary_domain'],canonical_signature=sig['sha256'],observed_atom_ids=sig['observed_atom_ids'],must_not_be_impossible=must,source_routes_complete=True,evidence=evidence));classes.setdefault(sig['sha256'],dict(representative_target_id=tid,members=[]))['members'].append(tid)
control_data=[]
for t in teachers:
    mid=t['model_id'];i=models[mid]['identity'];lex=lexica[i['view']];indices={c:u for u,c in enumerate(lex['unit_symbols'])};key=dict(t['actual_key'])
    def encode(word):return ''.join(key[indices[c]] for c in word)
    extra=[word for word in sorted(lex['words']) if word not in t['selected_words'] and len(encode(word))<=128][:6];assert len(extra)==6;words=t['selected_words']+extra;raws=[encode(w) for w in words];assert raws[:6]==i['observed_occurrences'];a=alphabets[i['source']]['atom_alphabet'];groups=[[raw] for raw in raws[:6]]
    for raw in raws[6:]:groups.append([raw,next(atom for atom in a if atom!=raw[0])+raw[1:]])
    queries=[[[indices[c] for c in word],raw] for word,raw in zip(words,raws)];control_data.append((mid,groups,queries));audit.append(dict(model_id=mid,actual_key=t['actual_key'],words=words,true_raws=raws,groups=groups,queries=queries,source_teacher='E590'))
for mid,groups,queries in control_data:add('KNOWN_SUPPLIED_WORDS',mid,groups,queries,must=True,evidence=dict(teacher_model=mid))
native_groups={}
for cell in cells:
    mid=cell['model_id'];i=models[mid]['identity'];source=i['source'];codegroups=[]
    for word in selected:
        route=routes[source,word];assert route['result']['paths_complete'] and route['result']['code_sequences'];codegroups.append(route['result']['code_sequences'])
    native_groups[mid]=append_route_groups(i['observed_occurrences'],codegroups,alphabets[source]['label_to_atom'],cell['source_cell']['direction']);assert len(native_groups[mid])==12
for q in load('results/E595/v1/questions.json')[8:14]:add('NATIVE_PRIOR_WORD_CHOICES',q['model_id'],native_groups[q['model_id']],q['constraints'],by_mid[q['model_id']],evidence=dict(experiment='E595',question_id=q['question_id']))
readable=['M0315','M0355','M0443','M0483'];old_cases=load('results/E597/v1/cases.json');selected_cases={r['model_id']:r for r in old_cases if r['kind']=='NATIVE_BASE_CHOSEN' and r['model_id'] in readable};assert len(selected_cases)==4
for mid in readable:add('NATIVE_RENDERED_UD_WORD_CHOICES',mid,native_groups[mid],selected_cases[mid]['selected_equations'],by_mid[mid],evidence=dict(experiment='E597',case_id=selected_cases[mid]['case_id'],posthoc_selection_not_language_prior=True))
for mid,groups,queries in control_data:add('KNOWN_BLIND_BASE',mid,groups,[],must=True,evidence=dict(teacher_model=mid))
for cell in cells:add('NATIVE_BASE',cell['model_id'],native_groups[cell['model_id']],[],cell,evidence=dict(original_E590_cell_id=cell['cell_id']))
assert len(cases)==298;savegz(out/'cases.jsonl.gz',cases);dump(out/'computation_classes.json',dict(classes=classes,targets=298,classes_count=len(classes),exact_formula_sharing_not_corpus_merge=True));dump(out/'control_truth_AUDIT_ONLY.json',audit);paths=[(out/s).as_posix() for s in ['cases.jsonl.gz','computation_classes.json','fixtures.stderr.txt']];target=Path('data/metadata/E601_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_expanded_native_search=True,bindings={s:sha(s) for s in paths},audit_only_bindings={(out/'control_truth_AUDIT_ONLY.json').as_posix():sha(out/'control_truth_AUDIT_ONLY.json')},targets=298,classes=len(classes),selected_training_words=selected));print(dict(targets=298,classes=len(classes),kind_counts=dict(collections.Counter(c['kind'] for c in cases)),max_auxiliary_domain=max(c['auxiliary_domain'] for c in cases)))
