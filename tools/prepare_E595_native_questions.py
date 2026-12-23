from pathlib import Path
from datetime import datetime,timezone
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E595_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E595/v1');out.mkdir(parents=True,exist_ok=False);models=load('results/E590/v1/models.json');by_id={m['model_id']:m for m in models};plans={r['model_id']:r for r in load('results/E592/v1/native_auxiliary_plan.json')};classes=load('results/E592/v1/native_equivalence_classes.json')['classes'];lexica=load('results/E590/v1/lexica.json');teachers={r['model_id']:r for r in load('results/E590/v1/control_truth_AUDIT_ONLY.json')};known=[];native=[]
for group in classes.values():
    controls=[mid for mid in group if by_id[mid]['population']=='KNOWN_CONTROL'];targets=[mid for mid in group if by_id[mid]['population']=='NATIVE_TRAIN' and by_id[mid]['identity']['max_codeword_length']==2]
    if controls:known.append(controls[0])
    if targets:native.append(targets[0])
known.sort();native.sort();assert len(known)==8 and len(native)==96;questions=[];audit_refs=[]
def add(kind,mid,constraints,must_survive=False,origin=None):
    questions.append(dict(question_id=len(questions),kind=kind,model_id=mid,constraints=constraints,canonical_signature=plans[mid]['canonical_signature'],must_not_be_impossible=must_survive,origin=origin))
for mid in known:
    m=by_id[mid];lex=lexica[m['identity']['view']];t=teachers[mid];words=[[lex['unit_symbols'].index(c) for c in word] for word in t['selected_words']];add('KNOWN_SUPPLIED_WORDS',mid,[[w,raw] for w,raw in zip(words,m['identity']['observed_occurrences'])],True,dict(teacher_model=mid,mode=t['mode']))
prior_positive_classes=set()
for path in load('results/E590/v1/summary.json')['decision_paths']:
    old=load(path);mid=old['model_id']
    if old['result']['status']!='POSSIBLE':continue
    prior_positive_classes.add(plans[mid]['canonical_signature'])
    if by_id[mid]['population']!='NATIVE_TRAIN':continue
    m=by_id[mid];words=sorted(set(map(tuple,lexica[m['identity']['view']]['plaintext_words'])));raws=sorted(set(m['identity']['observed_occurrences']));w=old['result']['witness'];constraints=[[list(words[choices[0]]),raw] for choices,raw in zip(w['certain_lexical_witness_indices'],raws)];add('NATIVE_CANDIDATE_WORDS',mid,constraints,True,dict(experiment='E590',decision_path=path));audit_refs.append(dict(model_id=mid,decision_path=path,chosen_constraints=constraints,chosen_word_unit_union=sorted({u for word,_ in constraints for u in word}),original_bindings=w['bindings']))
assert len(audit_refs)==6
for mid in known:add('KNOWN_BLIND_BASE',mid,[],True)
for mid in native:add('NATIVE_BASE',mid,[],plans[mid]['canonical_signature'] in prior_positive_classes)
assert len(questions)==118;dump(out/'questions.json',questions);dump(out/'candidate_origin_AUDIT_ONLY.json',audit_refs);dump(out/'representatives.json',dict(known=known,native=native,full_model_classes=classes));target=Path('data/metadata/E595_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file() and s.name!='candidate_origin_AUDIT_ONLY.json'];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_native_queries=True,bindings={s:sha(s) for s in paths},audit_only_bindings={(out/'candidate_origin_AUDIT_ONLY.json').as_posix():sha(out/'candidate_origin_AUDIT_ONLY.json')},questions=118,known_classes=8,native_L2_classes=96));print(dict(questions=118,known=8,native=96))
