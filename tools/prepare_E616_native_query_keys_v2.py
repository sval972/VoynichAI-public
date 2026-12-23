from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E616_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E616/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_query_key_enumeration'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==14
models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};ledger={m['model_id']:m for m in load('results/E610/v1/model_augmentation_ledger.json')};alphabets=load('results/E590/v1/alphabets.json');renderers={}
for source,a in alphabets.items():
    rows=[line.split() for line in Path(source).read_text(encoding='utf-8-sig').splitlines()[4:] if line.strip()];table=dict(rows);assert len(table)==len(rows) and all(len(row)==2 for row in rows) and sorted(table)==a['formal_labels'];renderers[source]={a['label_to_atom'][label]:table[label] for label in a['formal_labels']}
cases=[]
with gzip.open('results/E610/v1/questions.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        q=json.loads(line)
        if not q['positive_queries']:continue
        m=ledger[q['model_id']];s=models[q['model_id']];kind='KNOWN_SUPPLIED' if m['kind']=='KNOWN' else 'NATIVE_FIXED_MAP';direction=m['source_cell']['source_cell']['direction'] if m['source_cell'] else 'FORWARD_UNITS';source=m['identity']['source'];assert set(s['atom_alphabet'])==set(renderers[source])
        cases.append(dict(question_id=q['question_id'],model_id=q['model_id'],old_question_id=q['origin_E605_question_id'],kind=kind,source=source,direction=direction,view=m['identity']['view'],origin_refs=q['origin_refs'],spec=dict(unit_inventory=s['unit_inventory'],atom_alphabet=s['atom_alphabet'],max_codeword_length=s['max_codeword_length'],queries=q['positive_queries'])))
assert len(cases)==240 and sum(c['kind']=='NATIVE_FIXED_MAP' for c in cases)==224;savegz(out/'cases.jsonl.gz',cases);dump(out/'renderers.json',renderers);paths=[x.as_posix() for x in out.iterdir() if x.is_file()];p=Path('data/metadata/E616_input_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_native_query_key_search=True,bindings={x:sha(x) for x in paths},questions=240,fixtures=14));print(dict(questions=240,native=224,known=16))
