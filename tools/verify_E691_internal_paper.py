from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','build_code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E691_'+n+'.json')['bindings'])
check_guard('E691_INTERNAL_V013_SOURCE_BOUND_BUILD');cfg=load('data/metadata/E691_preregistration.json');out=Path('results/E691/v1');paper=Path('papers/component_cipher_controls/v0.13');old=load('results/E645/v1/claims.json');allclaims=load(out/'claims.json');new=load(out/'new_claims.json');assert len(old)==1092 and len(new)==47 and allclaims==old+new and len(allclaims)==1139;assert (paper/'inherited_claims_v012.json').read_bytes()==Path('results/E645/v1/claims.json').read_bytes();assert (paper/'claim_table.md').read_text(encoding='utf8').startswith(Path('papers/component_cipher_controls/v0.12/claim_table.md').read_text(encoding='utf8'))
for spec,r in zip(cfg['claims'],new,strict=True):
    b=Path(spec['source']).read_bytes();value=json.loads(b)
    for key in spec['path']:value=value[key]
    assert type(value) is int and value==spec['expected'] and r==dict(**spec,value=value,source_sha256=sha256(b).hexdigest())
values={r['id']:r['value'] for r in new};m=(paper/'manuscript.md').read_text(encoding='utf8');displays=re.findall(r'(?<![0-9])([0-9][0-9,]*) \((C\d+)\)',m);assert {cid for display,cid in displays}==set(values)
for display,cid in displays:assert display.replace(',','')==str(values[cid])
derived=load(out/'derived_displays.json');assert derived==cfg['derived_displays']==load(paper/'derived_displays.json');expected={}
for r in derived:
    scale=10**r['decimal_places'];numerator=100*values[r['numerator']]*scale;denominator=values[r['denominator']];q,rem=divmod(numerator,denominator);q+=int(2*rem>=denominator);display=str(q//scale)+'.'+str(q%scale).zfill(r['decimal_places']);assert display==r['display'];expected[r['id']]=display
shown=re.findall(r'([0-9]+\.[0-9]+)% \((D\d+)\)',m);assert {i for v,i in shown}==set(expected)
for value,i in shown:assert value==expected[i]
assert values['C1094']+values['C1095']+values['C1096']==values['C1093'];assert values['C1095']+values['C1096']==values['C1138'];assert values['C1100']+values['C1101']+values['C1104']==values['C1102']+values['C1103']+values['C1104']==values['C1099'];assert values['C1100']+values['C1101']==values['C1105'];assert values['C1114']+values['C1115']==values['C1113'];assert values['C1116']<=values['C1114'];assert values['C1120']+values['C1121']+values['C1122']==values['C1119'];assert values['C1117']==9*values['C1118'];assert values['C1128']+values['C1129']+values['C1130']==values['C1127'];assert values['C1133']==values['C1134']==values['C1131'];assert values['C1136']==values['C1137']==values['C1139'];assert values['C1112']<=values['C1111'];assert '{{' not in m
scope=['Unsubmitted and unpublished','No manuscript language','Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','designer-exposed DEVELOPMENT','not new blind validation','conditional preference','not calibrated','no common','whole-word','do not reverse','not a shared','source accuracy','novelty','human authorship/responsibility','not a decipherment announcement']
normalized=' '.join(m.lower().split())
for phrase in scope:assert phrase.lower() in normalized,phrase
links=0
for path in paper.glob('*.md'):
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf8')):
        if target.startswith(('http://','https://')):continue
        dest=(path.parent/target.split('#')[0]).resolve();assert dest.is_relative_to(Path.cwd()) and dest.exists(),target;links+=1
audit=dict(all_complete=True,status='PASS_SELECTED_NEW_SOURCES_AND_EXACT_INHERITED_DEFINITIONS',inherited_claims=1092,new_claims=47,total_claims=1139,new_numeric_displays=len(displays),derived_displays=len(shown),derived_definitions=4,local_links=links,plain_language_complete=True,scope_checks=len(scope),retrospective=True,no_fresh_global_historical_source_reaudit=True,published=False,external_review=False,novelty_established=False,no_decipherment=True,utc=datetime.now(timezone.utc).isoformat());dump(out/'independent_internal_v013_audit.json',audit);p=paper/'readiness_audited.md';assert not p.exists();p.write_text('PASS internal selected-source/number/arithmetic/link/scope audit and exact inherited claim preservation. Unsubmitted/unpublished. Not external scholarly review or historical-source re-audit. Novelty, source redistribution, human authorship/responsibility, external replication and linguistic/palaeographic review unresolved. No decipherment claim.\n',encoding='utf8');print(audit)
