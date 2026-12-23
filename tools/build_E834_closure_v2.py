"""Preserve the failed count assertion and original draft; correct additively."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/seal_E834.py').read_text().replace('==189','==122').replace('PASS189bindings','PASS122bindings').replace('requirements agree/189bindings','requirements agree/122bindings')
s=s.replace('E834_WILLIS_READINESS_AUDIT_REPORT.md','E834_WILLIS_READINESS_AUDIT_REPORT_v2.md')
s=s.replace("paths=['logs/storage", "paths=['reports/E834_WILLIS_READINESS_AUDIT_REPORT.md','logs/storage_resume_2026_10_03/OP_E834_seal_v1.log','logs/storage_resume_2026_10_03/OP_E834_seal_v1_guard.json']+['logs/storage")
(R/'tools/seal_E834_v2.py').open('xb').write(s.encode())
report=(R/'reports/E834_WILLIS_READINESS_AUDIT_REPORT.md').read_text().replace('checked189bindings','checked122bindings')
report=report.replace('# E834 — Known symbolic rules do not yet make a physical reading control','# E834 — Known symbolic rules do not yet make a physical reading control (v2)\n\nCorrection19October2026: original unsealed draft incorrectly said189 final audit\nbindings. The saved audit actually checked122. Closure v1 caught that count before\nstate/exposure/seal writes; original draft/helper/failed guard preserved. This\nadditive edition corrects the reporting count only; original actual audit is\nunchanged and was not rerun. No additional source access or scientific result.')
(R/'reports/E834_WILLIS_READINESS_AUDIT_REPORT_v2.md').open('xb').write(report.encode())
