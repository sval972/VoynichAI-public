"""Retain original failed fixture; additive source-free qualification edition."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];p=R/'tools/qualify_E844.py';original=p.read_bytes();text=original.decode('utf8')
old="assert q.fragment(raw,meta,reg)==q.scan('أَب ب، ج',set(letters),set(marks))"
new="assert q.fragment(raw,{**meta,'view_eligibility':['INCLUSIVE','UNMARKED_PARAGRAPHS']},reg)==q.scan('أَب ب، ج',set(letters),set(marks))"
assert text.count(old)==1
text=text.replace(old,new).replace("OUT=io.BASE+'/qualification'","OUT=io.BASE+'/qualification_v2'").replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'")
with (R/'tools/qualify_E844_v2.py').open('xb') as f:f.write(text.encode('utf8'))
with (R/'data/metadata/E844_source_free_qualification_correction.json').open('x',encoding='utf8') as f:json.dump(dict(original_script_sha256=hashlib.sha256(original).hexdigest(),cause='synthetic XML metadata used a dummy view label; actual source checker correctly rejected it',change='give XML fragment fixture its correct E115 view labels; separate output namespace, original qualifier retained',no_actual_source_selection_or_count_before_correction=True),f,indent=2);f.write('\n')
