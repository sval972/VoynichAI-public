from pathlib import Path
import sys,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E659_'+n+'.json')['bindings'])
check_guard('E659_INDEPENDENT_DIRECTION_QUALIFICATION_AUDIT')
assert load('results/E659/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
p=load('data/metadata/E659_preregistration.json');out=Path('results/E659/v1/INPUT');out.mkdir(exist_ok=False);split=load('data/metadata/folio_split.json')
records=[r for r in read('results/E030/v1/records.jsonl.gz') if r['view'] in p['views'] and r['split']=='train'];types=load('results/E596/v1/types_by_witness.json');refs=read('results/E596/v1/selected_token_references.jsonl.gz');membership=load('results/E596/v1/locus_membership.json')
actualrefs=[];byword={};byview={v:[] for v in p['views']}
for r in sorted(records,key=lambda r:(r['view'],r['locus_id'])):
    assert split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
    assert len(r['tokens'])==len(r['units'])==len(r['spans']);byview[r['view']].append(r)
    for i,(word,us,spans) in enumerate(zip(r['tokens'],r['units'],r['spans'],strict=True)):
        actualrefs.append(dict(view=r['view'],word=word,locus_id=r['locus_id'],token_index=i,page=r['page'],folio_group=r['folio_group'],split='train'))
        assert us and [s['code'] for s in spans]==us and spans[0]['start']==0 and spans[-1]['end']==len(word) and all(s['start']<s['end'] for s in spans) and all(a['end']==b['start'] for a,b in zip(spans,spans[1:]))
        k=(r['view'],word)
        if k not in byword:byword[k]=dict(view=r['view'],word=word,occurrences=0,codepoint_length=len(word),formal_units=us,formal_length=len(us),formal_spans=spans,first_locus_id=r['locus_id'],first_token_index=i,first_page=r['page'],first_folio_group=r['folio_group'],source_line_start=r['source_line_start'],source_line_end=r['source_line_end'],source_sha256=r['source_sha256'])
        d=byword[k];assert d['formal_units']==us and d['formal_spans']==spans;d['occurrences']+=1
key=lambda r:(r['view'],r['locus_id'],r['token_index'])
assert sorted(actualrefs,key=key)==sorted(refs,key=key)
for v in p['views']:
    assert {w for vv,w in byword if vv==v}==set(types[v])
    assert {(r['locus_id'],r['page'],r['folio_group']) for r in byview[v]}=={(r['locus_id'],r['page'],r['folio_group']) for r in membership[v]}
    unitswords=[(tuple(d['formal_units']),d['word']) for (vv,w),d in byword.items() if vv==v];assert len({us for us,w in unitswords})==len(unitswords)
ledger=[byword[k] for k in sorted(byword)];savegz(out/'type_representations.jsonl.gz',ledger)
native={v:{rep:dict(sorted(collections.Counter(d['codepoint_length' if rep=='EVA_CODEPOINT' else 'formal_length'] for d in ledger if d['view']==v).items())) for rep in p['representations']} for v in p['views']}
old=load('results/E377/v1/fitting_vocabularies.json');vocabs={v:[r['word'] for r in old[v]] for v in p['vocabularies'] if v in old}
for v,file in [('MED_AR_LETTERS_FULL_V1','full_development_vocabulary.jsonl.gz'),('MED_AR_LETTERS_SYSTEMATIC10000_V1','systematic10000_vocabulary.jsonl.gz')]:vocabs[v]=[r['word'] for r in read('results/E653/v1/SOURCE/'+file)]
assert all(len(ws)==len(set(ws)) for ws in vocabs.values())
source={v:dict(sorted(collections.Counter(map(len,ws)).items())) for v,ws in vocabs.items()}
questions=[]
for v in p['views']:
    for rep in p['representations']:
        for name in p['vocabularies']:
            for L in p['bounds']:
                for family in p['families']:
                    th=native[v][rep];sh=source[name];assert all(len(h)<=256 and all(1<=ell<=256 for ell in h) and sum(h.values())<=100000 for h in [th,sh])
                    questions.append(dict(question_id=f'Q{len(questions):03}',witness_view=v,native_representation=rep,vocabulary_view=name,family=family,L=L,target_length_counts=th,source_length_counts=sh,total_distinct_type_capacity_excluded=(sum(th.values())>sum(sh.values())) if family!='NATIVE_TO_PLAIN_ALLOW_COLLISIONS' else None))
assert len(questions)==216;dump(out/'questions.json',questions);dump(out/'histograms.json',dict(native=native,source=source))
dump(out/'training_exposure.json',dict(no_protected_text_or_images=True,all_refs_verified=len(refs),types_by_witness={v:len(types[v]) for v in p['views']},retained_loci_by_witness={v:len(byview[v]) for v in p['views']},faithful_transcription_units_not_physical_glyphs=True,original_eligibility='E030 strict retained P0/P1prose,at least3tokens',no_exceptions_or_changed_tokenization=True,medical_role='EXTERNAL_DEVELOPMENT_ENTIRE_WORK'));print(dict(questions=216,types=len(ledger)))

