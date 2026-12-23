"""Bind completed image-panel evidence including original technical failure."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    out=ROOT/'results/E1113/manifest.json';assert not out.exists()
    audit=json.loads((ROOT/'results/E1113/v1/audit.json').read_text());assert audit['passed']
    review=json.loads((ROOT/'results/E1113/v1/visual_review.json').read_text());assert review['outcome']=='UNASSESSABLE_PANEL'
    report=(ROOT/'reports/E1113_Q_PHYSICAL_REPORT.md').read_text(encoding='utf-8');assert '3815250' in report and '2425346' in report
    paths=[p for d in ('results/E1113/v1','logs/E1113','logs/q_physical_preparation','data/images/E1113') for p in (ROOT/d).rglob('*') if p.is_file()]
    for d in ('tools','experiments','data/metadata','reports'):
        paths += [p for p in (ROOT/d).glob('*E1113*') if p.is_file()]
    paths += [ROOT/'src/statistics/q_physical_panel.py',ROOT/'tests/test_q_physical_panel.py']
    out.write_text(json.dumps(dict(outcome=review['outcome'],scope_closed=True,audit_passed=True,
        visual_judgments_not_independently_certified=True,bindings={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}),indent=2)+'\n',encoding='utf-8')
    print('E1113 sealed; panel unassessable; no crop or request budget remaining')
if __name__=='__main__':main()
