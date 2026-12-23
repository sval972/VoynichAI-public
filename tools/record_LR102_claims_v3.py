"""Preserve both line-wrap failures; bind every corrected anchor before output."""
from pathlib import Path
from datetime import datetime,timezone
import ast,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
t=ast.parse(Path('tools/record_LR102_review.py').read_text(encoding='utf8'))
claims=next(ast.literal_eval(n.value) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(a,ast.Name) and a.id=='claims' for a in n.targets))
fix={'C04':'strongly ambiguous','C06':'give the details'};rows=[]
for cid,kind,n,anchor,claim in claims:
    anchor=fix.get(cid,anchor)
    lines=Path(f'data/processed/LR102_paper_readability/page_{n:03d}.txt').read_text(encoding='utf8').splitlines()
    hits=[i for i,s in enumerate(lines,1) if anchor in s];assert hits,(cid,n,anchor)
    rows.append(dict(id=cid,status=kind,page=n,anchor=anchor,line_indices=hits,claim=claim))
dest=Path('results/LR102/v1/source_claims.json');assert not dest.exists()
dump(dest,dict(source='literature/raw/LR102/tagger_author_v1.pdf',source_sha256=sha('literature/raw/LR102/tagger_author_v1.pdf'),claims=rows,source_claims_not_independently_linguistically_verified=True))
dump(Path('logs/LR102_review_record_anchor_failures.json'),dict(utc=datetime.now(timezone.utc).isoformat(),failures=[dict(script='tools/record_LR102_review.py',anchor='C04',cause='phrase crossed line break',read_view_receipts_written=True),dict(script='tools/record_LR102_claims_v2.py',anchor='C06',cause='another phrase crossed line break',claims_written=False)],corrections=fix,scientific_claims_or_views_changed=False))
print(dict(claims=len(rows),receipts_preserved=True))
