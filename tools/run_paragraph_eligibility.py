from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.corpus.paragraph_eligibility import classify
out=Path('results/E113/v1');out.mkdir(parents=True,exist_ok=True);reg=load('data/metadata/E113_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h
nodes=[r for r in readgz('results/E112/v1/nodes.jsonl.gz') if r['tag']=='p'];rows=[]
for r in nodes:rows.append(dict(path=r['id'],byte_start=r['byte_start'],byte_end=r['byte_end'],raw_sha256=r['raw_sha256'],book_path=r['book_path'],annotation_ids=r['annotation_ids'],**classify(r['inclusive_text'],r['annotation_ids'])))
savegz(out/'paragraphs.jsonl.gz',rows)
def summarize(rr):
 n=len(rr);ch=sum(r['characters'] for r in rr);ee=[r for r in rr if r['eligible']];ec=sum(r['characters'] for r in ee)
 return dict(paragraphs=n,characters=ch,eligible_paragraphs=len(ee),eligible_characters=ec,eligible_paragraph_fraction=len(ee)/n,eligible_character_fraction=ec/ch,excluded_paragraphs=n-len(ee),reasons=dict(Counter(x for r in rr for x in r['reasons'])),empty_paragraphs=sum(r['characters']==0 for r in rr))
s=dict(overall=summarize(rows),books={b:summarize([r for r in rows if r['book_path']==b]) for b in sorted({r['book_path'] for r in rows})},model_ready=False,main_holdout_used=False,scope='Decoded characters including whitespace; structure-only diagnostic, not lexical eligibility or representative corpus coverage.')
dump(out/'summary.json',s);print(s)
