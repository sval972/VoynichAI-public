"""Add source anchors after preserved v1 line-wrap assertion failure."""
from pathlib import Path
from datetime import datetime,timezone
import ast,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
old=Path('tools/record_LR102_review.py')
tree=ast.parse(old.read_text(encoding='utf8'))
claims=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='claims' for t in n.targets))
rows=[]
for cid,kind,n,anchor,claim in claims:
    if cid=='C04':anchor='strongly ambiguous'
    p=Path(f'data/processed/LR102_paper_readability/page_{n:03d}.txt')
    hits=[i for i,s in enumerate(p.read_text(encoding='utf8').splitlines(),1) if anchor in s]
    assert hits,(cid,n,anchor)
    rows.append(dict(id=cid,status=kind,page=n,anchor=anchor,line_indices=hits,claim=claim))
r=Path('results/LR102/v1/source_claims.json');assert not r.exists()
assert load('results/LR102/v1/read_scope.json')['manual_attestation']
assert load('results/LR102/v1/visual_view_receipt.json')['actual_view_calls']==6
dump(r,dict(source='literature/raw/LR102/tagger_author_v1.pdf',source_sha256=sha('literature/raw/LR102/tagger_author_v1.pdf'),claims=rows,source_claims_not_independently_linguistically_verified=True))
dump(Path('logs/LR102_review_record_v1_failure.json'),dict(utc=datetime.now(timezone.utc).isoformat(),cause='C04 anchor crossed a source line break; read/view receipts completed before assertion, no claims output. V2 changes anchor only, preserves receipts and original script.',original_script_sha256=sha(old),views_repeated=False,scientific_claims_changed=False))
print(dict(claims=len(rows),existing_read_view_receipts_preserved=True))
