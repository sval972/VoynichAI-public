from pathlib import Path
import sys,re,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E538_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E538_build_binding_v1.json')['bindings']);o=Path('results/E538/v1');paper=Path('papers/component_cipher_controls/v0.10');old=load('results/E508/v1/claims.json');all_claims=load(o/'claims.json');new=load(o/'new_claims.json');assert len(old)==1001 and all_claims[:1001]==old and all_claims[1001:]==new
assert (paper/'inherited_claims_v09.json').read_bytes()==Path('results/E508/v1/claims.json').read_bytes()
for spec,row in zip(p['claims'],new):
    value=json.loads(Path(spec['source']).read_text(encoding='utf8'))
    for key in spec['path']:value=value[key]
    if spec['operation']=='length':value=len(value)
    else:assert spec['operation']=='value'
    assert value==spec['expected']==row['value'] and type(value)==type(spec['expected'])
    assert row==dict(**spec,value=value,source_sha256=hashlib.sha256(Path(spec['source']).read_bytes()).hexdigest())
by={r['id']:r for r in new};m=(paper/'manuscript.md').read_text(encoding='utf8');displays=re.findall(r'([^\s|→]+) \((C\d+)\)',m)
assert set(re.findall(r'\((C\d+)\)',m))==set(by)
for display,cid in displays:assert display==str(by[cid]['value'])
assert (paper/'claim_table.md').read_text(encoding='utf8').startswith(Path('papers/component_cipher_controls/v0.9/claim_table.md').read_text(encoding='utf8'))
for phrase in ['Unsubmitted and unpublished','all1001inherited claim definitions','No manuscript language','correct original words retained','not a fraction of Voynich deciphered','oracle vocabulary coverage','unequal word-count','older word-first backtracker times out','original report remain intact','not external replication','Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']:
    assert phrase.lower() in m.lower(),phrase
data=load(paper/'figures/dictionary_superset_ambiguity_data.json');variants=load('results/E536/v1/dictionary_variant_inputs.json')[:5];cases=load('results/E536/v1/summary.json')['cases'];assert data['added_words']==[len(v['extra_words']) for v in variants]
assert data['complete_keys']==[next(c['solutions'] for c in cases if c['variant']==v['identity'] and c['seed']==0) for v in variants]
assert data['original_word_types_supplied']==473 and data['known_unitizer_supplied'] and data['one_dependent_constructed_control']
assert load('results/E537/v1/independent_table_propagation_audit.json')['status']=='pass'
with Image.open(paper/'figures/dictionary_superset_ambiguity.png') as im:assert im.size==(1800,900)
review=load('data/metadata/E538_figure_visual_review.json');assert review['figure_sha256']==sha(review['figure_path']) and review['labels_scope_and_points_readable'] and review['source_or_native_pixels_viewed']==0
links=0
for path in paper.glob('*.md'):
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf8')):
        if target.startswith(('https://','http://')):continue
        dest=(path.parent/target.split('#')[0]).resolve();assert dest.is_relative_to(Path.cwd()) and dest.exists(),target;links+=1
dump(o/'independent_paper_audit.json',dict(status='pass',inherited_claims=1001,new_claims=len(new),numeric_displays=len(displays),local_links=links,figure_data_checked=True,plain_language_complete=True,external_peer_review=False,native_decipherment=False))
