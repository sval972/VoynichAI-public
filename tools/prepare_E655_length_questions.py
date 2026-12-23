from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','preparation_code_freeze']:verify_bindings(load('data/metadata/E655_'+n+'.json')['bindings'])
check_guard('E655_INDEPENDENT_LENGTH_QUALIFICATION_AUDIT');p=load('data/metadata/E655_preregistration.json');out=Path('results/E655/v1/INPUT');out.mkdir(exist_ok=False);start=time.monotonic();types=load('results/E596/v1/types_by_witness.json');split=load('data/metadata/folio_split.json');refs=read('results/E596/v1/selected_token_references.jsonl.gz');seen={v:set() for v in p['witnesses']};nrefs=collections.Counter();loci={v:set() for v in p['witnesses']}
for r in refs:
    assert r['view'] in seen and r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];seen[r['view']].add(r['word']);nrefs[r['view']]+=1;loci[r['view']].add((r['locus_id'],r['page'],r['folio_group']))
membership=load('results/E596/v1/locus_membership.json')
for v in p['witnesses']:assert set(types[v])==seen[v] and len(types[v])==len(seen[v]) and loci[v]=={(r['locus_id'],r['page'],r['folio_group']) for r in membership[v]}
old=load('results/E377/v1/fitting_vocabularies.json');vocabs={v:[r['word'] for r in old[v]] for v in p['vocabularies'] if v in old}
for v,file in [('MED_AR_LETTERS_FULL_V1','full_development_vocabulary.jsonl.gz'),('MED_AR_LETTERS_SYSTEMATIC10000_V1','systematic10000_vocabulary.jsonl.gz')]:vocabs[v]=[r['word'] for r in read('results/E653/v1/SOURCE/'+file)]
assert all(len(ws)==len(set(ws)) and all(type(w) is str and w for w in ws) for ws in list(types.values())+list(vocabs.values()))
target={v:dict(sorted(collections.Counter(map(len,types[v])).items())) for v in p['witnesses']};source={v:dict(sorted(collections.Counter(map(len,vocabs[v])).items())) for v in p['vocabularies']};questions=[]
for witness in p['witnesses']:
    for vocab in p['vocabularies']:
        for L in p['max_lengths']:
            th=target[witness];sh=source[vocab];reasons=[]
            for name,hist in [('target',th),('source',sh)]:
                if len(hist)>256 or any(not 1<=ell<=256 for ell in hist) or sum(hist.values())>100000:reasons.append(name+'_OUTSIDE_REGISTERED_LENGTH_OR_TYPE_SCOPE')
            questions.append(dict(question_id=f'Q{len(questions):03}',witness_view=witness,vocabulary_view=vocab,max_expansion=L,target_length_counts=th,source_length_counts=sh,supported=not reasons,not_ready_reasons=reasons,total_type_capacity_excluded=sum(th.values())>sum(sh.values())))
assert len(questions)==36;dump(out/'questions.json',questions);dump(out/'histograms.json',dict(target=target,source=source,unit='literal Unicode codepoints in exact registered views',not_physical_glyphs_or_earlier_primitive_renderer=True))
dump(out/'training_exposure.json',dict(status='REUSED_FROZEN_EXPLORATORY_TRAIN_TYPES',witnesses=p['witnesses'],tokens_by_witness=dict(nrefs),loci_by_witness={v:len(s) for v,s in loci.items()},word_types_by_witness={v:len(types[v]) for v in p['witnesses']},new_length_statistics=True,no_validation_final_or_image_read=True,no_witness_source_normalization_or_merge=True,medical_work_role='EXTERNAL_DEVELOPMENT_ENTIRE_WORK',active_fitting_dictionary_files_unchanged=True));dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',questions=36,supported=sum(c['supported'] for c in questions),no_protected_exposure=True,seconds=time.monotonic()-start));print(dict(questions=36,supported=sum(c['supported'] for c in questions)))
