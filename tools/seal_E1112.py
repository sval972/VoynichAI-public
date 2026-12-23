"""Seal verified E1112 outputs and report without replaying source text."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    out = ROOT / 'results/E1112/manifest.json'
    assert not out.exists()
    summary = json.loads((ROOT/'results/E1112/v1/summary.json').read_text())
    audit = json.loads((ROOT/'results/E1112/v1/audit.json').read_text())
    report = (ROOT/'reports/E1112_PRODUCTIVE_Q_WORD_REPORT.md').read_text(encoding='utf-8')
    assert audit['passed'] and summary['outcome'] == 'JOINT_NOT_SUPPORTED'
    for c in summary['configurations']:
        for key in ('local_over_rawqy', 'local_over_word'):
            assert f"{c['gains'][key]['equal_group']:.6f}" in report
    paths = [p for d in ('results/E1112/v1', 'logs/E1112') for p in (ROOT/d).rglob('*') if p.is_file()]
    for d in ('tools','data/metadata','experiments','reports'):
        paths += [p for p in (ROOT/d).glob('*E1112*') if p.is_file()]
    paths += [ROOT/p for p in ('results/E1112/production_output_freeze.json',
        'src/statistics/productive_q_words.py','src/statistics/productive_q_evaluation.py',
        'tests/test_productive_q_words.py','tests/test_productive_q_evaluation.py',
        'tests/test_E1112_word_oracle.py')]
    out.write_text(json.dumps(dict(audit_passed=True,report_table_checked=True,
        outcome=summary['outcome'],fixed_grid_closed=True,
        bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1112 sealed; fixed productive-q word model not supported')

if __name__ == '__main__':
    main()
