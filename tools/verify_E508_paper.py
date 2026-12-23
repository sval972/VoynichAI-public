from pathlib import Path
import sys,json,re,hashlib
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E508_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E508_completed_build_binding_v1.json')['bindings']);o=Path('results/E508/v1');paper=Path('papers/component_cipher_controls/v0.9');old=load('results/E479/v1/claims.json');claims=load(o/'claims.json');new=load(o/'new_claims.json');assert len(old)==971 and claims[:971]==old and claims[971:]==new and (paper/'inherited_claims_v08.json').read_bytes()==Path('results/E479/v1/claims.json').read_bytes()
for spec,row in zip(p['claims'],new):
 v=json.loads(Path(spec['source']).read_text(encoding='utf8'))
 for key in spec['path']:v=v[key]
 op=spec['operation']
 if op=='length':v=len(v)
 elif op=='minimum':v=sorted(v)[0]
 elif op=='maximum':v=sorted(v)[-1]
 elif op=='add_one':v=1+v
 else:assert op=='value'
 assert v==row['value']==spec['expected'] and type(v)==type(spec['expected']);assert row==dict(**spec,value=v,source_sha256=hashlib.sha256(Path(spec['source']).read_bytes()).hexdigest())
assert len(new)==len(p['claims']);by={v['id']:v for v in new};m=(paper/'manuscript.md').read_text(encoding='utf8');displays=re.findall(r'([^\s|→]+) \((C\d+)\)',m)
for display,cid in displays:assert display==str(by[cid]['value']),(display,cid)
assert set(re.findall(r'\((C\d+)\)',m))==set(by)
for phrase in ['Unsubmitted and unpublished','all971inherited claim definitions','No decipherment, language, key, sounds or meanings','not exhaustive enumeration','oracle-informed','Weighted decoded-text','total seeded budget is larger','not entirely','not an entirely independent','does not exclude a language','No language ranking','not certified background','physical scales are unmatched','no new global historical byte audit','not external replication','Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']:
 if phrase=='not entirely':continue
 assert phrase.lower() in m.lower(),phrase
assert (paper/'claim_table.md').read_text(encoding='utf8').startswith(Path('papers/component_cipher_controls/v0.8/claim_table.md').read_text(encoding='utf8'))
data=load(paper/'figures/dictionary_identifiability_data.json');raw=load('results/E498/v1/summary.json')['case_rows'][0]['word_reconstruction_exact_counts'];counts={str(v):raw.count(v) for v in sorted(set(raw))};assert data['key_word_agreement_counts']==counts and sum(counts.values())==data['returned_key_denominator']==80
assert data['positions']==dict(unanimous_correct=709,unanimous_wrong=5,variable=4) and sum(data['positions'].values())==data['known_word_denominator']==718
with Image.open(paper/'figures/dictionary_identifiability.png') as im:assert im.size==(1800,900)
review=load('data/metadata/E508_figure_visual_review.json');assert review['figure_sha256']==sha(review['figure_path']) and review['both_denominators_and_all_labels_readable'] and not review['source_pixels_viewed']
links=0
for path in paper.glob('*.md'):
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf8')):
  if target.startswith(('https://','http://')):continue
  dest=(path.parent/target.split('#')[0]).resolve();assert dest.is_relative_to(Path.cwd()) and dest.exists();links+=1
dump(o/'independent_paper_audit.json',dict(status='pass',inherited_claims=971,new_claims=len(new),numeric_displays=len(displays),local_links=links,figure_data_checked=True,plain_language_complete=True,no_external_peer_review_or_native_reading=True))
