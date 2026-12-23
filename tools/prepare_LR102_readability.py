from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
r=load('results/LR102/v1/extraction_receipt_v3.json');out=Path('data/processed/LR102_paper_readability');assert not out.exists();out.mkdir(parents=True)
index=[]
for p in r['pages']:
    raw=Path(p['path']).read_text(encoding='utf8');lines=raw.splitlines();readable=[re.sub(r'[ \t]+',' ',x).strip() for x in lines]
    dest=out/Path(p['path']).name;dest.write_bytes(('\n'.join(readable)+'\n').encode('utf8'))
    index.append(dict(PDF_page_one_based=p['PDF_page_one_based'],raw_source_page=p['path'],raw_sha256=p['sha256'],readability_path=dest.as_posix(),readability_sha256=sha(dest),line_mapping='Readability line i corresponds to raw extracted page line i; horizontal spaces/tabs collapsed ONLY in this paper-reading derivative.',raw_lines=len(lines)))
dump(Path('results/LR102/v1/readability_index.json'),dict(utc=datetime.now(timezone.utc).isoformat(),paper_not_corpus_normalization=True,originalPDF_and_raw_extractions_unchanged=True,pages=index))
for p in index:
    lines=Path(p['readability_path']).read_text(encoding='utf8').splitlines()
    headings=[(i+1,x) for i,x in enumerate(lines) if re.match(r'^(?:\d+(?:\.\d+)*\s+[A-Z]|References|Conclusion)',x)]
    print(p['PDF_page_one_based'],headings[:4])
