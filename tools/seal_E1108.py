"""Verify report bindings and seal the completed E1108 block."""
import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    output=ROOT/'results/E1108/manifest.json'
    assert not output.exists()
    audit=json.loads((ROOT/'results/E1108/v1/audit.json').read_text())
    summary=json.loads((ROOT/'results/E1108/v1/summary.json').read_text())
    report=(ROOT/'reports/E1108_LINE_RESET_REPORT.md').read_text(encoding='utf-8')
    assert audit['passed'] and summary['outcome']=='INCONCLUSIVE' and summary['within_check']
    for r in summary['configurations']:
        for value in (r['within']['gains']['continue_over_reset']['equal_group'],
                      r['cross']['gains']['continue_over_reset']['equal_group'],
                      r['cross']['gains']['continue_over_reset']['bootstrap_low'],
                      r['cross']['gains']['continue_over_reset']['bootstrap_high'],
                      r['cross']['gains']['adapt_over_reset']['equal_group']):
            assert f'{value:.6f}' in report
    paths=[p for p in (ROOT/'results/E1108/v1').rglob('*') if p.is_file()]
    for directory in ('tools','data/metadata','experiments','reports','logs/E1108'):
        paths.extend(p for p in (ROOT/directory).glob('*') if p.is_file() and
                     ('E1108' in p.name or directory=='logs/E1108'))
    paths.extend([ROOT/'src/statistics/line_reset.py',ROOT/'tests/test_line_reset.py'])
    output.write_text(json.dumps(dict(audit_passed=True,report_table_checked=True,
        bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1108 sealed; frozen INCONCLUSIVE outcome preserved')

if __name__=='__main__':
    main()
