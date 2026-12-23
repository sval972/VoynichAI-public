from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
def create(path,text):
    p=Path(path);assert not p.exists();p.write_text(text,encoding='utf8')
source=Path('src/corpus/public_drive_metadata_rows.py').read_text(encoding='utf8')
source=source.replace('self.max_rows=max_rows','self.max_rows=max_rows;self.name_cell_depth=None')
source=source.replace("if self.current is not None:\n            ids=", "if self.current is not None:\n            if a.get('data-column-id')=='16':self.name_cell_depth=depth\n            ids=")
source=source.replace("if 'JxSEve' in a.get('class','').split():","if self.name_cell_depth is not None and 'JxSEve' in a.get('class','').split():")
source=source.replace("self.stack=self.stack[:index]","if self.name_cell_depth is not None and self.name_cell_depth>=index+1:self.name_cell_depth=None\n        self.stack=self.stack[:index]")
source=source.replace('self.current=None;self.capture=None\n    def close','self.current=None;self.capture=None;self.name_cell_depth=None\n    def close')
create('src/corpus/public_drive_metadata_rows_v2.py',source)
test=Path('tests/test_public_drive_metadata_rows.py').read_text(encoding='utf8').replace('from src.corpus.public_drive_metadata_rows import','from src.corpus.public_drive_metadata_rows_v2 import')
test=test.replace('<div data-id="\'+identity+\'"><div class=', '<td data-column-id="16"><div data-id="\'+identity+\'"><div class=')
test=test.replace("+name+'</div></div>'+extra+'</div>'", "+name+'</div></div>'+extra+'</td></div>'")
test=test.replace("if __name__=='__main__':unittest.main()",'''    def test_date_size_columns_not_names(self):
        text=row().replace('</td></div>','</td><td data-column-id="2"><div class="JxSEve" aria-label="Modified today">today</div></td><td data-column-id="1"><div class="JxSEve" aria-label="Size: 57 KB">57 KB</div></td></div>')
        self.assertEqual(parse(text)[0]['raw_name_text'],'f001r.tif')
    def test_name_class_without_name_column_refuses(self):
        self.assertEqual(parse(row().replace('data-column-id="16"','data-column-id="2"'))[0]['status'],'REFUSED_METADATA_ROW')

if __name__=='__main__':unittest.main()
''')
create('tests/test_public_drive_metadata_rows_v2.py',test)
prep=Path('tools/prepare_E557_requests.py').read_text(encoding='utf8').replace('from src.corpus.public_drive_metadata_rows import','from src.corpus.public_drive_metadata_rows_v2 import').replace("p=load('data/metadata/E557_preregistration.json');verify_bindings(p['bindings']);", "p=load('data/metadata/E557_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E557_v2_binding.json')['bindings']);")
prep=prep.replace("pattern='test_public_drive_metadata_rows.py'","pattern='test_public_drive_metadata_rows_v2.py'").replace('result.testsRun==8','result.testsRun==10').replace("assert len(rows)==4 and all(r['status']=='SAFE_OBSERVED_DOCUMENT_METADATA' and r['kind']=='FOLDER_LABEL' for r in rows)","assert len(rows)==5 and all(r['status']=='SAFE_OBSERVED_DOCUMENT_METADATA' for r in rows);folders=[r for r in rows if r['kind']=='FOLDER_LABEL'];assert len(folders)==4")
prep=prep.replace("[r['raw_aria_label'] for r in rows]==expected and len({r['doc_id'] for r in rows})==4","[r['raw_aria_label'] for r in folders]==expected and len({r['doc_id'] for r in folders})==4")
prep=prep.replace('enumerate(rows,1)','enumerate(folders,1)');create('tools/prepare_E557_requests_v2.py',prep)
for name in ['acquire_E557_metadata','freeze_E557_inventory','verify_E557_inventory']:
    text=Path('tools/'+name+'.py').read_text(encoding='utf8').replace('from src.corpus.public_drive_metadata_rows import','from src.corpus.public_drive_metadata_rows_v2 import')
    text=text.replace("p=load('data/metadata/E557_preregistration.json');", "verify_bindings(load('data/metadata/E557_v2_binding.json')['bindings']);p=load('data/metadata/E557_preregistration.json');")
    if name=='verify_E557_inventory':
        text=text.replace("names=[n for n in descendants if 'JxSEve' in dict(n['attrs']).get('class','').split()]", "cells=[n for n in descendants if dict(n['attrs']).get('data-column-id')=='16'];names=[n for c in cells for n in walk(c) if 'JxSEve' in dict(n['attrs']).get('class','').split()]")
    create('tools/'+name+'_v2.py',text)
protocol='experiments/E557_V2_EXPLICIT_FILENAME_COLUMN_AMENDMENT.md';create(protocol,'''# E557 v2 — Explicit filename-column correction before child requests

The eight source-free v1 fixtures passed, but application to the saved root refused all five actual document rows because styled date/size fields were also treated as names. The four-folder prediction concerned folder rows, not total document rows: a fifth README PDF row is now disclosed. No child request or payload occurred; original code, refusal, guard and registration are immutable.

V2 restricts name nodes to descendants of the explicit data-column-id=16 column. Ten fixtures include realistic date/size columns and a name-like node in a wrong column. Preserve all five observed root rows, select only the original four folder labels for the unchanged four-request budget. The README is metadata only and not requested. P1 retains four distinct folder IDs; P2 remains a full-page f1r metadata candidate. No changes to folio identity, protected roles, payload ban, request limits or absence/completeness caveats.

Freeze v2 code and prior refusal before qualification/root application and before any child request. Use a separately written element-tree audit constrained to the name column. This is a schema correction based on already opened root metadata, not a change after seeing child results.
''')
paths=['tools/prepare_E557_v2_registration.py',protocol,'src/corpus/public_drive_metadata_rows_v2.py','tests/test_public_drive_metadata_rows_v2.py']+['tools/'+n+'_v2.py' for n in ['prepare_E557_requests','acquire_E557_metadata','freeze_E557_inventory','verify_E557_inventory']]+['results/E557/root_parser_v1_refusal.json','logs/storage_resume_2026_10_03/E557_QUALIFIED_ROOT_ID_ASSOCIATION_guard.json','logs/storage_resume_2026_10_03/E557_QUALIFIED_ROOT_ID_ASSOCIATION.log']
target=Path('data/metadata/E557_v2_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_child_requests=True,original_failure_preserved=True,bindings={s:sha(s) for s in paths}));registration_commit('E557_V2',paths+[target.as_posix()],'Preserve root-schema refusal and freeze explicit filename-column reader before child requests')
