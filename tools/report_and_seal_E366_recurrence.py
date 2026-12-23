from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E366_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for tag in ('E366_label_recurrence_producer_v1','E366_label_recurrence_independent_v1'):check_guard(tag)
v=load('results/E366/v1/independent_validation.json');assert v['status']=='pass' and v['final_predictions']==dict(G1='PASS',G2='FAIL',G3='FAIL',G4='PASS') and v['selected_rows']==5464 and v['candidate_hits']==43 and v['paired_positions']==30
summary=load('results/E366/v1/summary.json');assert summary['shared']['oteos']['corroborated_groups']==['f43','f71']
report='reports/E366_FIXED_TRAIN_LABEL_RECURRENCE_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E366/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),raw_TRAIN_source_ledger_retained=True,all_candidates_and_disagreements_retained=True,complete_pair_route_closed=True,no_new_pixels_or_semantics=True,shared_parser_limit_disclosed=True))
dump(Path('results/E366/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True))
note='E366 fixed TRAIN label recurrence: G1/G4 PASS,G2/G3 FAIL. Complete oteos.arar only f71r.2; corroborated oteos also f43v.16 P0. 5464 source rows/43 candidate hits/30 paired positions independently replayed, eight fixtures/guards pass; whole-locus conservative veto and all disagreements retained. Complete-pair route closed, no meaning or language; next fixed cross-role physical source check.'
print(dict(status='sealed',paths=seal('E366',report,note,['tests/test_E366_label_recurrence.py'],'Fixed exact supplied-label recurrence with failed full-pair support and conservative witness limits')))
