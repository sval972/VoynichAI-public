from pathlib import Path
import sys,collections,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.atomic_units import UnitMap
from src.statistics.word_power_necessities import word_power
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E671_'+n+'.json')['bindings'])
p=load('data/metadata/E671_preregistration.json');out=Path('results/E671/v1/INPUT');out.mkdir(parents=True,exist_ok=False)
suite=unittest.TestSuite(unittest.defaultTestLoader.discover('tests',pattern=pat) for pat in ['test_atomic_units.py','test_word_power_necessities.py']);assert suite.countTestCases()==21
tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful();dump(out/'fixtures.json',dict(passed=True,tests=tr.testsRun))
maps={s:UnitMap.read('data/raw/E008_sources/'+f) for s,f in [('ZL','STA-Eva_def.bit'),('IT','STA-EvaT_def.bit')]}
rows=[]
for i,w in enumerate(load('results/E670/v1/NATIVE/all_matched_center_types.json')):
    for s in p['sources']:
        units,spans=maps[s].encode(w['word'])
        rows.append(dict(cohort=w['descriptor'],source_id=s,word=w['word'],occurrences=w['occurrences'],E670_type_index=i,references=w['references'],formal_units=units,formal_spans=spans,EVA_CODEPOINT_power=word_power(w['word']),STA_FORMAL_power=word_power(units)))
savegz(out/'native_types.jsonl.gz',rows)
source=list(read('results/E660/v1/INPUT/source_type_powers.jsonl.gz'))
def bins(rs):return [dict(feature=list(k),types=v) for k,v in sorted(collections.Counter((x['length'],x['maximal_exponent']) for x in rs).items())]
questions=[]
for cohort in p['cohorts']:
    for s in p['sources']:
        for rep in p['representations']:
            th=bins(r[rep+'_power'] for r in rows if r['cohort']==cohort and r['source_id']==s)
            for vocab in p['vocabularies']:
                sh=bins(r['power'] for r in source if r['vocabulary_view']==vocab)
                for L in p['bounds']:
                    for family in p['families']:questions.append(dict(question_id=f'Q{len(questions):03}',cohort=cohort,source_id=s,representation=rep,vocabulary_view=vocab,L=L,family=family,target_feature_counts=th,source_feature_counts=sh))
assert len(questions)==432;dump(out/'questions.json',questions);dump(out/'summary.json',dict(all_complete=True,native_type_rows=len(rows),questions=len(questions),no_original_corpus_membership_changed=True,all_native_inputs_already_TRAIN_exposed=True));print(dict(native_rows=len(rows),questions=len(questions)))
