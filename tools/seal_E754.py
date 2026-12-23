from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
audit=json.loads((root/'results/E754/v1/independent_audit.json').read_text());assert audit['status']=='PASS'
bindings={}
for name in ['E754_preregistration.json','E754_code_freeze.json']:
    bindings.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
paths=[p.relative_to(root).as_posix() for p in (root/'data/raw/external_methods/E754').rglob('*') if p.is_file()]
paths+=['src/corpus/article_pdf_route.py','tests/test_article_pdf_route.py']
note='E754 exact article delivery: 2GETs/111601bytes; literal citation PDF route source-bound, then HTTP403/296byte HTML refusal. P0PASS/P1metadataPASS/P2PDF NOT_READY. No article content/page/native/protected read; independently checked spans/hashes/order and clean guard. ScopeCLOSED.'
print(seal('E754','reports/E754_PRIMARY_ARTICLE_ADMISSION_REPORT.md',note,paths,
           'Restricted documentary delivery metadata and refused PDF request; no rule or article-content qualification',bindings))
