"""Seal completed E1107 artifacts; does not rerun the experiment."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    out=ROOT/'results/E1107/manifest.json'
    assert not out.exists()
    audit=json.loads((ROOT/'results/E1107/v1/audit.json').read_text())
    assert audit['passed'] and audit['no_production_imports']
    report=(ROOT/'reports/E1107_WORD_SCREENING_REPORT.md').read_text(encoding='utf-8')
    summary=json.loads((ROOT/'results/E1107/v1/summary.json').read_text())
    assert not summary['primary'] and not summary['secondary']
    for row in summary['configurations']:
        for name in ('state_over_lex','lex_over_edge'):
            assert f"{row['gains'][name]['equal_group']:.6f}" in report
        assert f"{row['gains']['state_over_lex']['bootstrap_low']:.6f}" in report
        assert f"{row['gains']['state_over_lex']['bootstrap_high']:.6f}" in report
    paths=[p for p in (ROOT/'results/E1107/v1').rglob('*') if p.is_file()]
    for directory in ('data/metadata','experiments','reports','tools','logs/E1107'):
        paths.extend(p for p in (ROOT/directory).glob('*') if p.is_file() and
                     ('E1107' in p.name or directory=='logs/E1107'))
    paths += [ROOT/'src/statistics/word_screening.py',ROOT/'tests/test_word_screening.py',
              ROOT/'experiments/20261026_CANDIDATE_DECISION_PACKET.md']
    bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}
    out.write_text(json.dumps(dict(audit_passed=True,report_table_checked=True,bindings=bindings),indent=2)+'\n',encoding='utf-8')
    print('E1107 sealed',len(bindings),'artifacts; negative result preserved')

if __name__=='__main__':
    main()
