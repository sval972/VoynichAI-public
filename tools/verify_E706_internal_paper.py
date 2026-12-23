"""Separate source/ledger/display/context check; no producer spec imports."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime,timezone
from fractions import Fraction
import json,re,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for stage in ['preregistration','build_code_freeze','output_freeze','audit_code_freeze']:
    verify_bindings(load('data/metadata/E706_'+stage+'.json')['bindings'])
check_guard('E706_V014_BUILD_V1')
cfg=load('data/metadata/E706_preregistration.json');out=Path('results/E706/v1');paper=Path('papers/component_cipher_controls/v0.14')
old=json.loads(Path('results/E691/v1/claims.json').read_bytes());new=load(out/'new_claims.json');allclaims=load(out/'claims.json')
assert len(old)==1139 and len(new)==65 and len(allclaims)==1204 and allclaims==old+new
assert len({r['id'] for r in allclaims})==len(allclaims)
assert [r['id'] for r in new]==['C'+str(i) for i in range(1140,1205)]
assert (paper/'inherited_claims_v013.json').read_bytes()==Path('results/E691/v1/claims.json').read_bytes()
assert (paper/'claim_table.md').read_bytes().startswith(Path('papers/component_cipher_controls/v0.13/claim_table.md').read_bytes())
assert (paper/'derived_displays.json').read_bytes()==Path('papers/component_cipher_controls/v0.13/derived_displays.json').read_bytes()
for spec,record in zip(cfg['claims'],new,strict=True):
    b=Path(spec['source']).read_bytes();obj=json.loads(b)
    if spec['context']:
        row=obj[spec['path'][0]]
        for k,v in spec['context'].items():assert row[k]==v
    value=obj
    for k in spec['path']:value=value[k]
    if spec['operation']=='integer_string':assert isinstance(value,str) and value.isdecimal();value=int(value)
    else:assert spec['operation']=='value'
    assert type(value) is int and value==spec['expected']
    assert record==dict(**spec,value=value,source_sha256=sha256(b).hexdigest())
v={r['label']:r['value'] for r in new};ids={r['id']:r['value'] for r in new}
assert v['PARTIAL_SCORES']==2*v['PARTIAL_MAPS']
assert v['LOCAL_SCORES']==2*v['LOCAL_CANDIDATES']
assert v['HEURISTIC_OPTIMA']+v['HEURISTIC_MISSES']==v['HEURISTIC_CASES']
assert Fraction(v['CUT_F1_NUM'],v['CUT_F1_DEN'])==Fraction(2*v['CUT_TP'],2*v['CUT_TP']+v['CUT_FP']+v['CUT_FN'])
assert v['FUTURE_CORRECT']+v['FUTURE_WRONG']+v['FUTURE_ABSTAIN']==v['FUTURE_TOTAL']
assert v['FORCED_CORRECT_INSTANCES']+v['FORCED_WRONG_INSTANCES']==v['FORCED_POSITION_INSTANCES']
assert v['FUTURE_FORCED_WRONG']==v['FUTURE_WRONG']+v['FUTURE_ABSTAIN']
assert v['FUTURE_WORDS_CORRECT']<=v['FUTURE_WORDS_TOTAL'] and v['CUT_SPANS']<=v['CUT_REFERENCE_WORDS']
assert v['ASSISTED_UNIQUE']<=v['ASSISTED_FOUND']<=v['ASSISTED_QUERIES']
m=(paper/'manuscript.md').read_text(encoding='utf8')
display=re.findall(r'(?<![0-9])([0-9][0-9,]*) \((C\d+)\)',m)
assert {i for text,i in display}==set(ids)
for text,i in display:assert text.replace(',','')==str(ids[i])
assert '{{' not in m and not re.search(r'\d\s*%',m)
normalized=' '.join(m.lower().split())
required=['Unsubmitted and unpublished','No manuscript language, sounds, meanings or actual key','not a decipherment announcement','retrospective synthesis','designer-exposed DEVELOPMENT','not new blind validation','known Arabic language','restricted observation event','distinct admissible spaced strings','not a calibrated probability','common normalizer','overlap is not an equality certificate','not independent replication','reference WORD','not predicted','without rewriting earlier receipts','independent internal checker implementation','not an independent researcher','Novelty, external scholarly review','human authorship/responsibility','not freshly audit every historical source byte','Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']
for phrase in required:assert phrase.lower() in normalized,phrase
links=0
for p in paper.glob('*.md'):
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text(encoding='utf8')):
        if target.startswith(('https://','http://')):continue
        target=target.split('#')[0]
        dest=(p.parent/target).resolve();assert dest.is_relative_to(Path.cwd().resolve()) and dest.exists(),(p,target)
        links+=1
result=dict(all_complete=True,status='PASS_INTERNAL_SELECTED_SOURCE_CONTEXT_DISPLAY_ARITHMETIC_SCOPE_AND_INHERITED_IDENTITY',inherited_claims=len(old),new_claims=len(new),total_claims=len(allclaims),new_displays=len(display),local_links=links,scope_checks=len(required),all_new_sources_freshly_hashed=True,fresh_full_historical_archive_audit=False,published=False,external_replication=False,novelty_established=False,utc=datetime.now(timezone.utc).isoformat())
dump(out/'independent_internal_v014_audit.json',result)
(paper/'readiness_audited.md').write_text('PASS internal selected-source/context/display/arithmetic/link/scope checks and exact preservation of inherited definitions. Unsubmitted and unpublished. Not external scholarly review or independent researcher replication. Novelty, redistribution rights, human authorship/responsibility and linguistic/palaeographic review remain unresolved. No decipherment claim.\n',encoding='utf8')
print(result)
