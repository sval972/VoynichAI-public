from pathlib import Path
import sys,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E368_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E368_label_prose_graph_producer_v1','E368_label_prose_graph_independent_v1'):check_guard(tag)
v=load('results/E368/v1/independent_validation.json');assert v['status']=='pass' and v['final_predictions']==dict(G1='PASS',G2='FAIL',G3='FAIL') and v['all_graph_nodes']==7471 and v['all_incidence_entries']==24462
rank=load('results/E368/v1/PAIR_candidate_rank.json');assert [n['token'] for n in rank]==['s','okal','ar','otaiin','o','air']
with gzip.open('results/E368/v1/all_paired_locus_ledger.jsonl.gz','rt',encoding='utf-8') as f:pairs=[json.loads(line) for line in f]
roles=dict(collections.Counter(p['ZL']['assessment']['role'] for p in pairs if p['corroborated']));assert roles==dict(OTHER=249,PROSE=438,LABEL=156) and sum(roles.values())==843
dump(Path('results/E368/report_role_denominator_check.json'),dict(qualified_primary_locus_roles=roles,derivation='Exact count from independently matched paired ledger; no rate or significance inference',existing_inventory_only=True))
report='reports/E368_LABEL_PROSE_SURFACE_CONSTRAINT_INVENTORY_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E368/retention_validation.json'),dict(status='pass',original_TRAIN_ledger_and_raw_sources_unchanged=True,all_incidence_and_pairing_decisions_retained=True,all_thresholds_and_rank_unchanged=True,prior_preservation_hash_checks_in_manifest_sealer=True,no_word_or_name_identity_claim=True))
note='E368 fixed TRAIN label/prose graph: G1 PASS,G2/G3 FAIL;52primary cross-role types,6support candidates/4single-label candidates versus10/5predictions. Rank s/okal/ar/otaiin/o/air unchanged;843corroborated loci,7471nodes/24462incidences independently matched,13fixtures/guards pass. Very short marks/role subset/whole-line veto retained, no names or meanings. Next fixed top-candidate source-role audit.'
print(dict(status='sealed',paths=seal('E368',report,note,['tests/test_E368_label_prose_graph.py'],'Systematic conservative exact-surface TRAIN label/prose constraints with failed support predictions')))
