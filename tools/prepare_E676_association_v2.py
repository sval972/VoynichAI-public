from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['locator_v4_output_freeze','association_output_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
old=Path('tools/associate_E676_cells.py').read_text(encoding='utf8')
new=old.replace("'association_code_freeze'","'association_code_freeze','association_v2_code_freeze'")
new=new.replace("results/E676/v1/ASSOCIATION'","results/E676/v1/ASSOCIATION_V2'")
new=new.replace("results/E676/v1/FRAMING_V3/all_text_show_operations.jsonl.gz","results/E676/v1/FRAMING_V4/all_page_located_operations.jsonl.gz")
start="page=op['pdf_page'];cm=op['reported_cm'];tm=op['reported_tm'];x=(cm[0]*tm[4]+cm[2]*tm[5]+cm[4])*160/72;y=(792-(cm[1]*tm[4]+cm[3]*tm[5]+cm[5]))*160/72;"
assert new.count(start)==1;new=new.replace(start,"page=op['pdf_page'];x,y=op['page_origin_pixel'];")
assert new.count("text=piece['extracted_string'];")==1;new=new.replace("text=piece['extracted_string'];","text=piece['font_decoded_label'];\n            if text is None:\n                cell['other_nonlayout'].append(dict(source_reference=ref,reason='UNKNOWN_FONT_LABEL_ENCODING',raw_hex=piece['raw_hex']));continue\n            ")
ast.parse(new);p=Path('tools/associate_E676_cells_v2.py');assert not p.exists();p.write_text(new,encoding='utf8')
paths=[p.as_posix(),'tools/prepare_E676_association_v2.py','src/corpus/pdf_table_locator.py','tests/test_pdf_table_locator.py','src/corpus/published_table_bridge.py','tests/test_published_table_bridge.py','data/metadata/E676_locator_v4_output_freeze.json']
f=Path('data/metadata/E676_association_v2_code_freeze.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},only_changes='Use exact Form-composed page coordinates and actual-font label decoding; all original identity/uncertainty gates unchanged',original_association_preserved=True,no_answer_used=True))
