from pathlib import Path
for p in ['tools/run_balanced_budget_continuation.py','tools/verify_balanced_budget_continuation.py','tools/report_balanced_multisource_fit.py','tools/record_research_checkpoint_v6.py']:compile(Path(p).read_text(encoding='utf-8-sig'),p,'exec')
print('Four authoring/verification scripts parse successfully.')
