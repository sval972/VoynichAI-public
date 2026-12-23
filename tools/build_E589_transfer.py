from pathlib import Path
for stem in ['prepare','run','freeze','verify']:
    source=Path('tools/'+stem+'_E587_transfer.py').read_text(encoding='utf8').replace('E587','E589').replace('finite_support_code_decision import FiniteSupportModel','partial_support_code_decision import PartialSupportModel').replace('FiniteSupportModel','PartialSupportModel').replace('FINITE_SUPPORT','PARTIAL_SUPPORT').replace('KNOWN_SUPPORT_AUDIT','KNOWN_PARTIAL_AUDIT').replace('finite_support','partial_support')
    target=Path('tools/'+stem+'_E589_transfer.py');assert not target.exists();target.write_text(source,encoding='utf8')
source=Path('tools/register_E587_transfer.py').read_text(encoding='utf8').replace('E587','E589').replace('FINITE_SUPPORT','PARTIAL_SUPPORT').replace('src/statistics/finite_support_code_decision.py','src/statistics/partial_support_code_decision.py').replace('results/E586/retention_validation.json','results/E588/retention_validation.json').replace('Freeze finite-support transfer','Freeze partial-support transfer')
source=source.replace("paths+=load('results/E581/v1/summary.json')", "paths+=['research/notes/E588_PARTIAL_SUPPORT_EXISTENCE_PROOF.md','tools/build_E589_transfer.py']\npaths+=load('results/E581/v1/summary.json')")
target=Path('tools/register_E589_transfer.py');assert not target.exists();target.write_text(source,encoding='utf8')
