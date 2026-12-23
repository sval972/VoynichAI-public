from pathlib import Path
import sys,collections,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E660_independent_powers import power
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E671_'+n+'.json')['bindings'])
check_guard('E671_LOCAL_NECESSITY_INPUT');p=load('data/metadata/E671_preregistration.json');out=Path('results/E671/v1/INPUT');assert load(out/'fixtures.json')==dict(passed=True,tests=21)
def formal(word,s):
    f='STA-Eva_def.bit' if s=='ZL' else 'STA-EvaT_def.bit';rules=[]
    for line_number,line in enumerate(Path('data/raw/E008_sources/'+f).read_text(encoding='utf-8-sig').splitlines()[4:],5):
        if not line.strip():continue
        code,spelling=line.split()
        if re.fullmatch('[a-z]+',spelling):rules.append((code,spelling,line_number))
    rules.sort(key=lambda x:-len(x[1]));occupied=[False]*len(word);selected=[]
    for code,spelling,line in rules:
        for i in range(len(word)-len(spelling)+1):
            end=i+len(spelling)
            if word[i:end]==spelling and not any(occupied[i:end]):selected.append(dict(start=i,end=end,code=code,rule_line=line));occupied[i:end]=[True]*len(spelling)
    assert all(occupied);selected.sort(key=lambda x:x['start']);return [s['code'] for s in selected],selected
expected=[];split=load('data/metadata/folio_split.json');native=load('results/E670/v1/NATIVE/all_matched_center_types.json')
for i,w in enumerate(native):
    for ref in w['references']:assert split[ref['folio_group']]['split']=='train' and ref['page'] in split[ref['folio_group']]['pages']
    for s in p['sources']:
        us,spans=formal(w['word'],s);expected.append(dict(cohort=w['descriptor'],source_id=s,word=w['word'],occurrences=w['occurrences'],E670_type_index=i,references=w['references'],formal_units=us,formal_spans=spans,EVA_CODEPOINT_power=power(w['word']),STA_FORMAL_power=power(us)))
assert list(read(out/'native_types.jsonl.gz'))==expected
primary={r['word'] for r in expected if r['cohort']==p['cohorts'][0]};edge={r['word'] for r in expected if r['cohort']==p['cohorts'][1]};assert primary<=edge and len(primary)==1438 and len(edge)==1720
source=list(read('results/E660/v1/INPUT/source_type_powers.jsonl.gz'))
for r in source:assert r['power']==power(r['word'])
def bins(rs):return [dict(feature=list(k),types=v) for k,v in sorted(collections.Counter((x['length'],x['maximal_exponent']) for x in rs).items())]
questions=[]
for cohort in p['cohorts']:
    for s in p['sources']:
        for rep in p['representations']:
            th=bins(r[rep+'_power'] for r in expected if r['cohort']==cohort and r['source_id']==s)
            for vocab in p['vocabularies']:
                sh=bins(r['power'] for r in source if r['vocabulary_view']==vocab)
                for L in p['bounds']:
                    for family in p['families']:questions.append(dict(question_id=f'Q{len(questions):03}',cohort=cohort,source_id=s,representation=rep,vocabulary_view=vocab,L=L,family=family,target_feature_counts=th,source_feature_counts=sh))
assert load(out/'questions.json')==questions and len(questions)==432
dump(out/'independent_audit.json',dict(all_complete=True,questions=432,native_types=len(expected),source_rows=len(source),original_atomic_fixtures=8,original_power_fixtures=13,independent_unoccupied_position_STA_priority_replay=True,primary_subset_of_edge=True,no_UnitMap_or_power_producer_import=True));print(dict(native_types=len(expected),questions=432))
