from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.native_inverse_casepack import literal_lexicon,formal_alphabet,render_routes,known_control
p=load('data/metadata/E590_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E590/v1');out.mkdir(parents=True,exist_ok=False)
stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_native_inverse_casepack'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==9
lexica={view:literal_lexicon([row['word'] for row in words]) for view,words in load('results/E377/v1/fitting_vocabularies.json').items()};alphabets={row['source']:formal_alphabet([r['code'] for r in row['all_rules']]) for row in load('results/E413/v1/source_relations.json')};old_inputs=load('results/E501/v1/inputs.json');source_cells=load('results/E501/v1/source_table_cells.json');teacher={r['case_id']:r for r in load('results/E377/v1/source_truth.json')};models=[];cells=[];truth=[];seen={}
def add(source,view,observed,bound,population):
    # Exact identity includes the complete formal alphabet and vocabulary view.
    identity=dict(source=source,view=view,observed_occurrences=observed,max_codeword_length=bound)
    digest=hashlib.sha256(json.dumps(identity,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()
    if digest not in seen:
        seen[digest]='M'+str(len(models)).zfill(4);models.append(dict(model_id=seen[digest],population=population,identity=identity,identity_sha256=digest))
    else:assert next(m for m in models if m['model_id']==seen[digest])['population']==population
    return seen[digest]
for source,a in alphabets.items():
    for view,lex in lexica.items():
        selected=teacher[view+'_00']['selected_plain_words']
        for mixed in [False,True]:
            spec,t=known_control(lex,selected,a,mixed);mid=add(source,view,spec['observed_occurrences'],spec['max_codeword_length'],'KNOWN_CONTROL');truth.append(dict(model_id=mid,source=source,view=view,mode='MIXED' if mixed else 'ONE_ATOM',**t))
for bound in [1,2]:
    for i,cell in enumerate(source_cells):
        old=old_inputs[cell['input_index']];view=cell['view'];source=cell['source'];assert old['vocabulary']==lexica[view]['words'] and old['direction']==cell['direction'] and old['vocabulary_view']==view
        raw=render_routes(old['oriented_code_routes'],alphabets[source]);mid=add(source,view,raw,bound,'NATIVE_TRAIN');cells.append(dict(cell_id=len(cells),source_cell_index=i,source_cell=cell,max_codeword_length=bound,model_id=mid))
assert len(cells)==512 and len(truth)==16
dump(out/'lexica.json',lexica);dump(out/'alphabets.json',alphabets);dump(out/'models.json',models);dump(out/'native_cells.json',cells);dump(out/'control_truth_AUDIT_ONLY.json',truth)
paths=[(out/s).as_posix() for s in ['fixtures.stderr.txt','lexica.json','alphabets.json','models.json','native_cells.json']];dump(Path('data/metadata/E590_input_freeze.json'),dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_native_inverse_inference=True,bindings={s:sha(s) for s in paths},audit_only_bindings={(out/'control_truth_AUDIT_ONLY.json').as_posix():sha(out/'control_truth_AUDIT_ONLY.json')},native_cells=512,known_controls=16,unique_models=len(models),inference_does_not_read_teacher_keys=True));print(dict(native_cells=512,known_controls=16,unique_models=len(models)))
