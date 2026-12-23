"""Seal the completed local-q joint prediction without rerunning it."""
import hashlib,json
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    output=ROOT/'results/E1110/manifest.json'
    assert not output.exists()
    audit=json.loads((ROOT/'results/E1110/v1/audit.json').read_text())
    summary=json.loads((ROOT/'results/E1110/v1/summary.json').read_text())
    report=(ROOT/'reports/E1110_LOCAL_Q_JOINT_REPORT.md').read_text(encoding='utf-8')
    assert audit['passed'] and summary['outcome']=='NO_ROBUST_DEPARTURE'
    for s in summary['configurations']:
        assert f"{s['all_pairs']['excess']:.6f}" in report
        assert f"{float(Fraction(s['all_pairs']['exact_mean'])):.6f}" in report
    paths=[p for p in (ROOT/'results/E1110/v1').rglob('*') if p.is_file()]
    paths += [p for p in (ROOT/'logs/E1110').rglob('*') if p.is_file()]
    for directory in ('tools','data/metadata','experiments','reports'):
        paths += [p for p in (ROOT/directory).glob('*E1110*') if p.is_file()]
    paths += [ROOT/'src/statistics/local_q_joint.py',ROOT/'tests/test_local_q_joint.py']
    output.write_text(json.dumps(dict(audit_passed=True,report_table_checked=True,
        bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1110 sealed; no robust departure and all finite draws retained')

if __name__=='__main__':
    main()
