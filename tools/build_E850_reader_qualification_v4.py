from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/qualify_E850_v3.py').read_text(encoding='utf8').replace("OUT=io.BASE+'/qualification/v3'","OUT=io.BASE+'/qualification/v4'").replace('tools/record_E850_reading.py','tools/record_E850_reading_v4.py').replace("qualified_version='v3_NATIVE_CERTUTIL_SIZE_REFUSAL'","qualified_version='v4_NATIVE_CERTUTIL_SIZE_REFUSAL_NESTED_READER'")
with (R/'tools/qualify_E850_v4.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
