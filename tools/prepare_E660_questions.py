from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.word_power_necessities import word_power
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E660_'+n+'.json')['bindings'])
check_guard('E660_INDEPENDENT_POWER_QUALIFICATION_AUDIT');assert load('results/E660/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
out=Path('results/E660/v1/INPUT');out.mkdir(exist_ok=False);native=[];source=[]
for i,d in enumerate(read('results/E659/v1/INPUT/type_representations.jsonl.gz')):
    for rep,seq in [('EVA_CODEPOINT',d['word']),('STA_FORMAL',d['formal_units'])]:
        native.append(dict(view=d['view'],representation=rep,word=d['word'],occurrences=d['occurrences'],prior_type_ledger_index=i,power=word_power(seq)))
old=load('results/E377/v1/fitting_vocabularies.json')
for v,rows in old.items():
    for i,r in enumerate(rows):source.append(dict(vocabulary_view=v,word=r['word'],source_index=i,source_path='results/E377/v1/fitting_vocabularies.json',power=word_power(r['word'])))
for v,f in [('MED_AR_LETTERS_FULL_V1','full_development_vocabulary.jsonl.gz'),('MED_AR_LETTERS_SYSTEMATIC10000_V1','systematic10000_vocabulary.jsonl.gz')]:
    path='results/E653/v1/SOURCE/'+f
    for i,r in enumerate(read(path)):source.append(dict(vocabulary_view=v,word=r['word'],source_index=i,source_path=path,power=word_power(r['word'])))
savegz(out/'native_type_powers.jsonl.gz',native);savegz(out/'source_type_powers.jsonl.gz',source)
def bins(rows):return [dict(feature=list(k),types=n) for k,n in sorted(collections.Counter((r['power']['length'],r['power']['maximal_exponent']) for r in rows).items())]
questions=[]
for oldq in load('results/E659/v1/INPUT/questions.json'):
    v=oldq['witness_view'];rep=oldq['native_representation'];name=oldq['vocabulary_view'];th=bins([r for r in native if r['view']==v and r['representation']==rep]);sh=bins([r for r in source if r['vocabulary_view']==name])
    assert len(th)<=256 and len(sh)<=256
    questions.append(dict(prior_length_question_id=oldq['question_id'],question_id=oldq['question_id'],witness_view=v,native_representation=rep,vocabulary_view=name,family=oldq['family'],L=oldq['L'],target_feature_counts=th,source_feature_counts=sh))
assert len(questions)==216;dump(out/'questions.json',questions)
dump(out/'training_exposure.json',dict(no_new_native_text_or_images=True,prior_training_exposure=load('results/E659/v1/INPUT/training_exposure.json'),native_type_representation_rows=len(native),source_type_rows=len(source),all_literal_types_preserved=True,no_semantic_crib_or_exception=True,source_work_role='DEVELOPMENT'))
print(dict(questions=216,native_rows=len(native),source_rows=len(source)))

