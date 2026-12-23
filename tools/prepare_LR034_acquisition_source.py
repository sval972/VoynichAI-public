"""Source-only adapter; no data request or pixel read during preparation."""
from pathlib import Path
old=Path('tools/acquire_LR033_selected_pages.py').read_text(encoding='utf-8')
old=old.replace('selection=load(\'data/metadata/LR033_page_selection_v1.json\')','selection=load(\'data/metadata/LR034_scope_registration.json\')').replace("amend=load('data/metadata/LR033_two_document_amendment_v2.json')",'amend=selection').replace("enumerate(selection['selected'],3)","enumerate(selection['selected'],1)").replace("sha('data/metadata/LR033_page_selection_v1.json')","sha('data/metadata/LR034_scope_registration.json')")
old=old.replace("target=Path(s['target_path']); receipt=", "target=Path(s['target_path']); target.parent.mkdir(parents=True,exist_ok=True); receipt=")
new=Path('tools/acquire_LR034_selected_pages.py'); assert not new.exists(); new.write_text(old,encoding='utf-8')
print('LR034 acquisition source prepared without source access')
