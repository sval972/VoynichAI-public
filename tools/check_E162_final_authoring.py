from pathlib import Path
for p in ['tools/report_balanced_budget_continuation_v2.py','tools/prepare_E162_checkpoint.py','tools/verify_E162_report_v2.py']:compile(Path(p).read_text(encoding='utf-8-sig'),p,'exec')
print('Report/checkpoint scripts parse.')
