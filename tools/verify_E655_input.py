from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','preparation_code_freeze','input_freeze']:verify_bindings(load('data/metadata/E655_'+n+'.json')['bindings'])
check_guard('E655_TRAIN_LENGTH_QUESTION_PREPARATION');p=load('data/metadata/E655_preregistration.json');out=Path('results/E655/v1/INPUT');types=load('results/E596/v1/types_by_witness.json');split=load('data/metadata/folio_split.json');refs=read('results/E596/v1/selected_token_references.jsonl.gz');words={v:set() for v in p['witnesses']};tokens=collections.Counter();loci={v:set() for v in p['witnesses']}
for row in refs:
    assert row['split']=='train' and split[row['folio_group']]['split']=='train' and row['page'] in split[row['folio_group']]['pages'];words[row['view']].add(row['word']);tokens[row['view']]+=1;loci[row['view']].add((row['locus_id'],row['page'],row['folio_group']))
for v in p['witnesses']:assert words[v]==set(types[v]) and len(types[v])==len(words[v])
old=load('results/E377/v1/fitting_vocabularies.json');vocabularies={v:[r['word'] for r in old[v]] for v in p['vocabularies'] if v in old}
vocabularies['MED_AR_LETTERS_FULL_V1']=[r['word'] for r in read('results/E653/v1/SOURCE/full_development_vocabulary.jsonl.gz')];vocabularies['MED_AR_LETTERS_SYSTEMATIC10000_V1']=[r['word'] for r in read('results/E653/v1/SOURCE/systematic10000_vocabulary.jsonl.gz')]
def lengths(items):
    assert len(items)==len(set(items));hist=collections.Counter()
    for word in items:assert isinstance(word,str) and word;hist[sum(1 for c in word)]+=1
    return dict(hist)
targets={v:lengths(types[v]) for v in p['witnesses']};sources={v:lengths(vocabularies[v]) for v in p['vocabularies']};got=load(out/'histograms.json');assert got['target']=={v:{str(k):n for k,n in h.items()} for v,h in targets.items()} and got['source']=={v:{str(k):n for k,n in h.items()} for v,h in sources.items()}
expected=[]
for v in p['witnesses']:
    for name in p['vocabularies']:
        for L in p['max_lengths']:
            th=targets[v];sh=sources[name];reasons=[]
            for label,h in [('target',th),('source',sh)]:
                if len(h)>256 or max(h,default=1)>256 or min(h,default=1)<1 or sum(h.values())>100000:reasons.append(label+'_OUTSIDE_REGISTERED_LENGTH_OR_TYPE_SCOPE')
            expected.append(dict(question_id=f'Q{len(expected):03}',witness_view=v,vocabulary_view=name,max_expansion=L,target_length_counts={str(k):n for k,n in th.items()},source_length_counts={str(k):n for k,n in sh.items()},supported=not reasons,not_ready_reasons=reasons,total_type_capacity_excluded=sum(th.values())>sum(sh.values())))
assert load(out/'questions.json')==expected and len(expected)==36;e=load(out/'training_exposure.json');assert e['tokens_by_witness']==dict(tokens) and e['word_types_by_witness']=={v:len(types[v]) for v in types} and e['loci_by_witness']=={v:len(s) for v,s in loci.items()} and e['no_validation_final_or_image_read']
dump(out/'independent_input_audit.json',dict(status='pass_exact_train_membership_type_lengths_and_all_fixed_questions',all_complete=True,questions=36,supported=sum(c['supported'] for c in expected),native_types={v:len(types[v]) for v in p['witnesses']},no_protected_data_or_merged_witnesses=True));print(dict(status='AUDITED_INPUT',questions=36))
