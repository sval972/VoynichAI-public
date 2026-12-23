"""Seal complete-line ordering evidence without a model rescue."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'results/E1115/manifest.json';assert not out.exists()
    audit=json.loads((ROOT/'results/E1115/v1/audit.json').read_text());assert audit['passed']
    summary=json.loads((ROOT/'results/E1115/v1/summary.json').read_text());assert summary['outcome']=='COMPLETE_CRITERION_NOT_MET'
    report=(ROOT/'reports/E1115_COMPLETE_LINE_ORDER_REPORT.md').read_text(encoding='utf-8')
    for c in summary['configurations']:assert f"{c['gains']['word_over_length']['equal_group']:.6f}" in report
    paths=[p for d in ('results/E1115/v1','logs/E1115','logs/line_order_preparation') for p in (ROOT/d).rglob('*') if p.is_file()]
    for d in ('tools','data/metadata','experiments','reports'):
        paths += [p for p in (ROOT/d).glob('*E1115*') if p.is_file()]
    paths += [ROOT/'src/statistics/complete_line_order.py',ROOT/'tests/test_complete_line_order.py']
    out.write_text(json.dumps(dict(outcome=summary['outcome'],grid_closed=True,audit_passed=True,
        report_table_checked=True,bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1115 sealed; complete line-affinity criterion not met')
if __name__=='__main__':main()
