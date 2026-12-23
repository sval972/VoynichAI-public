from pathlib import Path
import sys,json,gzip,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E369_scope_registration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
start=time.perf_counter();R=Path('results/E369/v1');assert not R.exists();R.mkdir(parents=True)
def gz(p):
    with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]
node=[n for n in gz('results/E368/v1/PAIR_all_surface_nodes.jsonl.gz') if n['token']==reg['selected_surface']];assert len(node)==1;n=node[0]
rows=gz('results/E366/v1/TRAIN_source_row_ledger.jsonl.gz');by={(r['source_id'],r['locus_id']):r for r in rows};assert len(by)==len(rows)
projection=[]
for incidence in n['incidence']:
    witnesses={s:by[s,incidence['locus_id']] for s in ('ZL','IT')}
    for s,r in witnesses.items():assert r['split']=='train' and r['segments'][incidence['token_index']]=='s' and r['locus_type']==incidence['locus_type']
    projection.append(dict(incidence=incidence,original_witness_rows=witnesses,not_intrinsic_word_or_pictured_object_certification=True))
dump(R/'all_fixed_s_source_projection.json',projection)
source_summary='The format allows short pieces of text to be individual characters as well as words. L0 describes text without a clear nearby drawing element. Other L subtypes distinguish several attributed illustration roles and extraneous writing. L1 is absent from the documented table. Paragraph subtypes describe different layouts. Locators give relative spatial relationships rather than image coordinates or linguistic word boundaries. Thus a single-token L0 record cannot by itself supply a pictured object name.'
assert len(source_summary.split())<=reg['source_summary_word_cap']
findings=dict(source_summary=source_summary,source_summary_words=len(source_summary.split()),source_quote_words=0,official_documentation_url='https://www.voynich.nu/software/ivtt/IVTFF_format.pdf',cached_version='2.0.2',consulted_extracted_line_range=[596,662],document_figures_or_examples_not_viewed=True,documented_label_codes=['L0','La','Lc','Lf','Ln','Lp','Ls','Lt','Lx','Lz'],undocumented_E368_policy_code='L1',undocumented_code_source_occurrences=sum(r['locus_type']=='L1' for r in rows),all_top_label_types=['L0'],source_establishes_pictured_object_identity=False,source_establishes_complete_linguistic_words=False,E368_fixed_counts_and_rank_unchanged=True,prose_and_label_source_roles_not_semantics=True)
assert findings['undocumented_code_source_occurrences']==0
dump(R/'documentary_findings.json',findings)
dump(R/'projection_summary.json',dict(fixed_surface='s',incidence_references=len(projection),label_incidence_references=sum(p['incidence']['role']=='LABEL' for p in projection),prose_incidence_references=sum(p['incidence']['role']=='PROSE' for p in projection),original_witness_row_references=2*len(projection),unique_source_locus_records=len({(s,p['incidence']['locus_id']) for p in projection for s in ('ZL','IT')}),semantic_anchor_readiness='NOT_READY',not_a_new_statistical_prediction=True,no_new_source_text_or_pixels=True,seconds=time.perf_counter()-start))
print(load(R/'projection_summary.json'))
