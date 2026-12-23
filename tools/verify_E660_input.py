from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E660_independent_powers import power
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E660_'+n+'.json')['bindings'])
check_guard('E660_TRAIN_POWER_QUESTION_PREPARATION');out=Path('results/E660/v1/INPUT')
expected_native=[]
for i,r in enumerate(read('results/E659/v1/INPUT/type_representations.jsonl.gz')):
    for rep,seq in [('EVA_CODEPOINT',r['word']),('STA_FORMAL',r['formal_units'])]:expected_native.append(dict(view=r['view'],representation=rep,word=r['word'],occurrences=r['occurrences'],prior_type_ledger_index=i,power=power(seq)))
assert read(out/'native_type_powers.jsonl.gz')==expected_native
expected_source=[];old=load('results/E377/v1/fitting_vocabularies.json')
for v,rs in old.items():
    assert len(rs)==len({r['word'] for r in rs})
    for i,r in enumerate(rs):expected_source.append(dict(vocabulary_view=v,word=r['word'],source_index=i,source_path='results/E377/v1/fitting_vocabularies.json',power=power(r['word'])))
for v,f in [('MED_AR_LETTERS_FULL_V1','full_development_vocabulary.jsonl.gz'),('MED_AR_LETTERS_SYSTEMATIC10000_V1','systematic10000_vocabulary.jsonl.gz')]:
    path='results/E653/v1/SOURCE/'+f;rs=read(path);assert len(rs)==len({r['word'] for r in rs})
    for i,r in enumerate(rs):expected_source.append(dict(vocabulary_view=v,word=r['word'],source_index=i,source_path=path,power=power(r['word'])))
assert read(out/'source_type_powers.jsonl.gz')==expected_source
qs=[]
for prior in load('results/E659/v1/INPUT/questions.json'):
    v=prior['witness_view'];rep=prior['native_representation'];name=prior['vocabulary_view']
    th=collections.Counter((r['power']['length'],r['power']['maximal_exponent']) for r in expected_native if r['view']==v and r['representation']==rep)
    sh=collections.Counter((r['power']['length'],r['power']['maximal_exponent']) for r in expected_source if r['vocabulary_view']==name)
    assert dict(collections.Counter({n:sum(k for (nn,e),k in th.items() if nn==n) for n,e in th}))=={int(k):x for k,x in prior['target_length_counts'].items()}
    assert {n:sum(k for (nn,e),k in sh.items() if nn==n) for n,e in sh}=={int(k):x for k,x in prior['source_length_counts'].items()}
    qs.append(dict(prior_length_question_id=prior['question_id'],question_id=prior['question_id'],witness_view=v,native_representation=rep,vocabulary_view=name,family=prior['family'],L=prior['L'],target_feature_counts=[dict(feature=list(k),types=n) for k,n in sorted(th.items())],source_feature_counts=[dict(feature=list(k),types=n) for k,n in sorted(sh.items())]))
assert load(out/'questions.json')==qs and len(qs)==216
e=load(out/'training_exposure.json');assert e['all_literal_types_preserved'] and e['no_new_native_text_or_images'] and e['prior_training_exposure']==load('results/E659/v1/INPUT/training_exposure.json')
dump(out/'independent_input_audit.json',dict(all_complete=True,status='pass_every_literal_type_root_and_feature_count',native_rows=len(expected_native),source_rows=len(expected_source),questions=216,no_producer_import=True));print(dict(questions=216))

