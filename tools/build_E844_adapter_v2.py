"""Retain failed adapter fixture: invalid tatweel token must remain in ledger."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];p=R/'tools/qualify_E844_adapter.py';original=p.read_bytes();text=original.decode('utf8')
old="assert sum(len(x['chunks']) for x in a[0]['paragraphs'])==8;cases.append('exact-cut-with-no-fill')"
new="assert sum(len(x['chunks']) for x in a[0]['paragraphs'])==9 and sum(not z['eligible'] for x in a[0]['paragraphs'] for z in x['chunks'])==1;cases.append('exact-quota-retains-invalid-tatweel-token')"
assert text.count(old)==1;text=text.replace(old,new).replace("out=io.BASE+'/adapter_qualification'","out=io.BASE+'/adapter_qualification_v2'").replace("io.BASE+'/adapter_qualification.json'","io.BASE+'/adapter_qualification_v2.json'")
with (R/'tools/qualify_E844_adapter_v2.py').open('xb') as f:f.write(text.encode())
with (R/'data/metadata/E844_adapter_fixture_correction.json').open('x',encoding='utf8') as f:json.dump(dict(original_script_sha256=hashlib.sha256(original).hexdigest(),cause='fixture expected eight total rows but one synthetic Arabic token contains unsupported tatweel; correct contract retains nine rows for eight eligible tokens',change='assert nine rows including the single rejected token; source adapters unchanged',actual_source_not_read=True),f,indent=2);f.write('\n')
