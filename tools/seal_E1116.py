"""Seal immutable-prediction novelty diagnostic and conserved negative outcome."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'results/E1116/manifest.json';assert not out.exists()
    audit=json.loads((ROOT/'results/E1116/v1/audit.json').read_text());assert audit['passed']
    summary=json.loads((ROOT/'results/E1116/v1/summary.json').read_text());assert summary['outcome']=='CRITERION_NOT_MET'
    report=(ROOT/'reports/E1116_UNSEEN_BASE_TRANSFER_REPORT.md').read_text(encoding='utf-8')
    for c in summary['configurations']:
        new=next(r for r in c['classes'] if r['category']=='NEW_BASE')
        assert f"{new['gain']['equal_group']:.6f}" in report
    paths=[p for d in ('results/E1116/v1','logs/E1116') for p in (ROOT/d).rglob('*') if p.is_file()]
    for d in ('tools','data/metadata','experiments','reports'):
        paths += [p for p in (ROOT/d).glob('*E1116*') if p.is_file()]
    paths += [ROOT/'src/statistics/unseen_base_transfer.py',ROOT/'tests/test_unseen_base_transfer.py']
    out.write_text(json.dumps(dict(outcome=summary['outcome'],audit_passed=True,diagnostic_closed=True,
        report_table_checked=True,bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1116 sealed; unseen-base robust criterion not met')
if __name__=='__main__':main()
