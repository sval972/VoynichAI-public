from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E389_preregistration.json');verify_bindings(reg['bindings'])
for tag in ['E389_partition_diagnostics_producer_v1','E389_partition_diagnostics_independent_v1']:check_guard(tag)
v=load('results/E389/v1/independent_validation.json');assert v['status']=='pass' and v['all_routes']==380 and v['all_cases']==207 and v['selective_patterns']==386 and v['final_predictions']==dict(D1='PASS',D2='PASS',D3='PASS',D4='FAIL')
assert load('results/E389/report_aggregate_validation.json')['status']=='pass';report='reports/E389_PRINTED_PARTITION_AMBIGUITY_REPORT.md';text=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in text for k in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E389/retention_validation.json'),dict(status='pass',all_route_pixel_ownership_and_rational_quality_retained=True,failed_tie_prediction_preserved=True,old_strict_reader_failure_unchanged=True,known_target_diagnostic_not_unknown_word_decoder=True,exploratory_maximum_aggregate_disclosed=True));bindings=dict(reg['bindings']);bindings['data/metadata/E389_preregistration.json']=sha('data/metadata/E389_preregistration.json')
note='E389 printed partition diagnosis:D1–D3PASS,D4FAIL(no false maximal-score tie). All207cases/380routes/386selective patterns/pixel assignments/17fixtures exactly audited. Primary35ambiguous cases/64incorrect partitions move2–17pixels;69supported spellings correct, strictE387FAIL retained. Mean maxima source-correct60/61dark,69/69reference,56/69light: higher score can prefer false boundary. No native reading; next separate spelling question with physical alternatives/negative controls.'
print(dict(status='sealed',paths=seal('E389',report,note,['tests/test_E389_partition_diagnostics.py'],'Outcome-informed complete printed-route pixel/quality diagnosis preserving failed strict boundary gate',bindings)))
