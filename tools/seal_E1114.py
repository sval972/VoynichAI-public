"""Seal failed-readiness evidence without post-gate analysis."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'results/E1114/manifest.json';assert not out.exists()
    audit=json.loads((ROOT/'results/E1114/v1/audit.json').read_text());assert audit['passed']
    summary=json.loads((ROOT/'results/E1114/v1/summary.json').read_text());assert summary==dict(outcome='UNASSESSABLE_SUPPORT',configurations=[])
    report=(ROOT/'reports/E1114_TWO_SIDED_REMAINDER_REPORT.md').read_text(encoding='utf-8')
    assert '35352' in report and '34627' in report
    paths=[p for d in ('results/E1114/v1','logs/E1114') for p in (ROOT/d).rglob('*') if p.is_file()]
    for d in ('tools','data/metadata','experiments','reports'):
        paths += [p for p in (ROOT/d).glob('*E1114*') if p.is_file()]
    paths += [ROOT/'src/statistics/two_sided_boundary.py',ROOT/'tests/test_two_sided_boundary.py']
    out.write_text(json.dumps(dict(audit_passed=True,outcome=summary['outcome'],grid_closed=True,
        no_effects_after_failed_support_gate=True,bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1114 sealed; inadequate identifying support preserved')
if __name__=='__main__':main()
