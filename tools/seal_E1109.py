"""Seal the verified q-prefix block, including original qualification failure."""
import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    output=ROOT/'results/E1109/manifest.json'
    assert not output.exists()
    audit=json.loads((ROOT/'results/E1109/v1/audit.json').read_text())
    summary=json.loads((ROOT/'results/E1109/v1/summary.json').read_text())
    report=(ROOT/'reports/E1109_Q_PREFIX_REPORT.md').read_text(encoding='utf-8')
    assert audit['passed'] and summary['outcome']=='NEIGHBOR_OR2_SUPPORTED'
    for r in summary['configurations']:
        for v in (r['expected']['decimal'],r['excess']['decimal'],r['log2_likelihood_ratio_or2']):
            assert f'{v:.6f}' in report
    paths=[p for p in (ROOT/'results/E1109/v1').rglob('*') if p.is_file()]
    paths += [p for p in (ROOT/'logs/E1109').rglob('*') if p.is_file()]
    for directory in ('tools','data/metadata','experiments','reports'):
        paths += [p for p in (ROOT/directory).glob('*E1109*') if p.is_file()]
    paths += [ROOT/'src/statistics/q_prefix_conditioning.py',ROOT/'tests/test_q_prefix_conditioning.py']
    output.write_text(json.dumps(dict(audit_passed=True,report_table_checked=True,
        bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1109 sealed; exact conditional positive and limitations retained')

if __name__=='__main__':
    main()
