from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for s in ['data/metadata/E561_preregistration.json','data/metadata/E561_output_freeze.json']:verify_bindings(load(s)['bindings'])
check_guard('E561_QUALIFIED_TECHNICAL_TEXT');p=load('data/metadata/E561_preregistration.json');data=Path(p['source_path']).read_bytes();order='little' if data[:2]==b'II' else 'big';get=lambda at,n:int.from_bytes(data[at:at+n],order);off=get(4,4);count=get(off,2);names={270:'ImageDescription',271:'Make',272:'Model',285:'PageName',305:'Software',306:'DateTime',315:'Artist',316:'HostComputer',700:'XMP',33432:'Copyright'};expected=[];strips=[]
for i in range(count):
    at=off+2+12*i;tag=get(at,2)
    if tag==273:strips.append(get(at+8,4))
    if tag in names:expected.append((at,tag))
rows=load('results/E561/selected_technical_text.json')['fields'];assert len(expected)==len(rows);checked=0
for (at,tag),r in zip(expected,rows):
    n=get(at+4,4);kind=get(at+2,2);assert r['tag']==tag and r['name']==names[tag] and r['count']==n and r['type']==kind and r['raw_entry_hex']==data[at:at+12].hex()
    if r['status']=='LITERAL_UTF8_TEXT_METADATA':
        loc=at+8 if n<=4 else get(at+8,4);assert loc==r['byte_offset'] and loc+n<=min(len(data),min(strips));raw=data[loc:loc+n];assert raw.hex()==r['exact_field_hex'];trimmed=raw.rstrip(b'\x00');assert trimmed.decode('utf8')==r['text'] and len(raw)-len(trimmed)==r['terminal_NUL_bytes'];checked+=1
dump(Path('results/E561/independent_text_range_audit.json'),dict(status='pass_scoped_declared_text_metadata',declared_selected_fields=len(rows),literal_fields_checked=checked,independent_integer_entry_and_byte_range_checks=True,no_pixel_or_XML_execution=True));print(dict(status='pass',fields=checked))
