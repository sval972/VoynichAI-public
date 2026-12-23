from pathlib import Path
from datetime import datetime,timezone
import sys,json,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.positive_encoder_alphabet_reduction import reduce_alphabet,canonical_signature,FIELDS
p=load('data/metadata/E592_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E592/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_positive_encoder_alphabet_reduction'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==22;models=[];queries=[];rename=str.maketrans({'0':'\ue100','1':'\ue101'})
for m in load('results/E588/v1/models.json'):
    if m['variant']!='BINARY':continue
    source=m['spec'];target=json.loads(json.dumps(source));target['atom_alphabet']=['\ue100','\ue101','\ue102'];target['observed_occurrences']=[s.translate(rename) for s in source['observed_occurrences']];reduced=reduce_alphabet(target);assert reduced['status']=='EQUIVALENT_POSITIVE_EXISTENCE';models.append(dict(model_name=m['model_name'],source=source,target=target,reduction=reduced,canonical_source=canonical_signature(source),canonical_target=canonical_signature(target)))
with Path('results/E588/v1/queries.jsonl').open(encoding='utf8') as stream:
    for line in stream:
        q=json.loads(line)
        if q['variant']!='BINARY':continue
        queries.append(dict(query_id=q['query_id'],source_model=q['model_name'],kind=q['kind'],source_constraints=q['constraints'],target_constraints=[[word,raw.translate(rename)] for word,raw in q['constraints']],source_original_query_id=q['original_query_id']))
assert len(models)==1537 and len(queries)==44805;dump(out/'models.json',models);dump(out/'queries.json',queries);native=[];classes=collections.defaultdict(list);lex=load('results/E590/v1/lexica.json');alph=load('results/E590/v1/alphabets.json')
for m in load('results/E590/v1/models.json'):
    identity=m['identity'];l=lex[identity['view']];spec=dict(plaintext_words=l['plaintext_words'],observed_occurrences=identity['observed_occurrences'],unit_inventory=l['unit_inventory'],atom_alphabet=alph[identity['source']]['atom_alphabet'],max_codeword_length=identity['max_codeword_length']);reduced=reduce_alphabet(spec);canonical=canonical_signature(spec);assert reduced['status']=='EQUIVALENT_POSITIVE_EXISTENCE' and reduced['auxiliary_domain']<=4096;rows=dict(model_id=m['model_id'],population=m['population'],source=identity['source'],view=identity['view'],source_spec_sha256=__import__('hashlib').sha256(json.dumps(spec,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest(),original_domain=reduced['original_domain'],auxiliary_domain=reduced['auxiliary_domain'],auxiliary_alphabet=reduced['auxiliary_model']['atom_alphabet'],removed_atoms=reduced['removed_atoms'],canonical_signature=canonical['sha256'],observed_atom_ids=canonical['observed_atom_ids']);native.append(rows);classes[canonical['sha256']].append(m['model_id'])
dump(out/'native_auxiliary_plan.json',native);dump(out/'native_equivalence_classes.json',dict(classes=classes,model_count=528,class_count=len(classes),no_native_outcomes_read=True));target=Path('data/metadata/E592_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_source_answer_transfer=True,bindings={s:sha(s) for s in paths},questions=44805,no_native_feasibility_run=True));print(dict(models=1537,questions=44805,native_models=528,native_classes=len(classes),largest_auxiliary_domain=max(r['auxiliary_domain'] for r in native)))
