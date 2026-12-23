from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E659_'+n+'.json')['bindings'])
check_guard('E659_TRAIN_DIRECTION_QUESTION_PREPARATION')
p=load('data/metadata/E659_preregistration.json');out=Path('results/E659/v1/INPUT');split=load('data/metadata/folio_split.json')
raw=[r for r in read('results/E030/v1/records.jsonl.gz') if r['view'] in p['views'] and r['split']=='train'];counts=collections.Counter();formals={};first={};references=[];loci={v:set() for v in p['views']}
for r in sorted(raw,key=lambda r:(r['view'],r['locus_id'])):
    assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];lid=(r['locus_id'],r['page'],r['folio_group']);assert lid not in loci[r['view']];loci[r['view']].add(lid)
    assert len(r['tokens'])==len(r['units'])==len(r['spans'])
    for i,w in enumerate(r['tokens']):
        k=(r['view'],w);us=r['units'][i];spans=r['spans'][i];counts[k]+=1
        assert us and [s['code'] for s in spans]==us and spans[0]['start']==0 and spans[-1]['end']==len(w) and all(s['start']<s['end'] for s in spans) and all(s['end']==t['start'] for s,t in zip(spans,spans[1:]))
        if k in formals:assert formals[k]==(us,spans)
        else:formals[k]=(us,spans);first[k]=(r,i)
        references.append(dict(view=r['view'],word=w,locus_id=r['locus_id'],token_index=i,page=r['page'],folio_group=r['folio_group'],split='train'))
types=load('results/E596/v1/types_by_witness.json');membership=load('results/E596/v1/locus_membership.json')
for v in p['views']:
    assert set(types[v])=={w for vv,w in counts if vv==v} and loci[v]=={(r['locus_id'],r['page'],r['folio_group']) for r in membership[v]}
    seqs=[tuple(us) for (vv,w),(us,spans) in formals.items() if vv==v];assert len(seqs)==len(set(seqs))
sortkey=lambda r:(r['view'],r['locus_id'],r['token_index'])
assert sorted(references,key=sortkey)==sorted(read('results/E596/v1/selected_token_references.jsonl.gz'),key=sortkey)
expected=[]
for k in sorted(counts):
    v,w=k;us,spans=formals[k];r,i=first[k];expected.append(dict(view=v,word=w,occurrences=counts[k],codepoint_length=sum(1 for ch in w),formal_units=us,formal_length=sum(1 for u in us),formal_spans=spans,first_locus_id=r['locus_id'],first_token_index=i,first_page=r['page'],first_folio_group=r['folio_group'],source_line_start=r['source_line_start'],source_line_end=r['source_line_end'],source_sha256=r['source_sha256']))
assert read(out/'type_representations.jsonl.gz')==expected
native={v:{rep:dict(collections.Counter(d['codepoint_length' if rep=='EVA_CODEPOINT' else 'formal_length'] for d in expected if d['view']==v)) for rep in p['representations']} for v in p['views']}
old=load('results/E377/v1/fitting_vocabularies.json');vocabs={v:[r['word'] for r in old[v]] for v in p['vocabularies'] if v in old}
for v,f in [('MED_AR_LETTERS_FULL_V1','full_development_vocabulary.jsonl.gz'),('MED_AR_LETTERS_SYSTEMATIC10000_V1','systematic10000_vocabulary.jsonl.gz')]:vocabs[v]=[r['word'] for r in read('results/E653/v1/SOURCE/'+f)]
assert all(len(ws)==len(set(ws)) for ws in vocabs.values());source={v:dict(collections.Counter(len(w) for w in ws)) for v,ws in vocabs.items()}
hist=load(out/'histograms.json');assert hist==dict(native={v:{rep:{str(k):n for k,n in h.items()} for rep,h in reps.items()} for v,reps in native.items()},source={v:{str(k):n for k,n in h.items()} for v,h in source.items()})
questions=[]
for v in p['views']:
    for rep in p['representations']:
        for name in p['vocabularies']:
            for L in p['bounds']:
                for family in p['families']:
                    th=native[v][rep];sh=source[name];questions.append(dict(question_id=f'Q{len(questions):03}',witness_view=v,native_representation=rep,vocabulary_view=name,family=family,L=L,target_length_counts={str(k):n for k,n in th.items()},source_length_counts={str(k):n for k,n in sh.items()},total_distinct_type_capacity_excluded=sum(th.values())>sum(sh.values()) if family!='NATIVE_TO_PLAIN_ALLOW_COLLISIONS' else None))
assert load(out/'questions.json')==questions
e=load(out/'training_exposure.json');assert e['no_protected_text_or_images'] and e['all_refs_verified']==19933 and e['types_by_witness']=={v:len(types[v]) for v in types}
dump(out/'independent_input_audit.json',dict(all_complete=True,status='pass_all_literal_and_formal_type_lengths',word_types=len(expected),token_refs=len(references),questions=216,no_protected_source_or_unit_merge=True));print(dict(types=len(expected),questions=216))

