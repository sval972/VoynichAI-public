from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard
reg=load('data/metadata/E369_scope_registration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E369_source_role_projection_v1')
def gz(p):
    with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]
rows=gz('results/E366/v1/TRAIN_source_row_ledger.jsonl.gz');nodes=gz('results/E368/v1/PAIR_all_surface_nodes.jsonl.gz');node=next(n for n in nodes if n['token']=='s');projection=load('results/E369/v1/all_fixed_s_source_projection.json')
assert [p['incidence'] for p in projection]==node['incidence']
for p in projection:
    for s in ('ZL','IT'):
        candidates=[r for r in rows if r['source_id']==s and r['locus_id']==p['incidence']['locus_id']];assert len(candidates)==1 and candidates[0]==p['original_witness_rows'][s] and candidates[0]['split']=='train'
assert len(projection)==16 and sum(p['incidence']['role']=='LABEL' for p in projection)==5 and all(p['incidence']['locus_type']=='L0' for p in projection if p['incidence']['role']=='LABEL')
f=load('results/E369/v1/documentary_findings.json');assert f['source_summary_words']==len(f['source_summary'].split())<=140 and f['source_quote_words']==0 and not f['source_establishes_pictured_object_identity']
doc=Path('data/raw/documentation/IVTFF_format_extracted.txt').read_text(encoding='utf-8');table=doc.split('Table 9: Definition of locus types')[-1].split('C  Text along')[0]
import re
codes=re.findall(r'^\s*(L[a-z0-9])\s',table,re.M);assert codes==f['documented_label_codes'] and 'L1' not in codes and sum(r['locus_type']=='L1' for r in rows)==f['undocumented_code_source_occurrences']==0
assert re.search(r'L0\s+It is not clearly near any drawing element',table)
dump(Path('results/E369/v1/independent_validation.json'),dict(status='pass',incidence_references=16,original_row_references=32,all_projection_fields_match_original=True,source_definition_literal_anchor_checked=True,undocumented_L1_unused=True,no_production_projection_import=True,source_summary_is_interpretation_not_independent_paleography=True,no_new_protected_text_or_images=True))
print('E369 exact projection/documentary role anchors verified')
