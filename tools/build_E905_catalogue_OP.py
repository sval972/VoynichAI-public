"""Instantiate frozen independent catalogue implementations for the new plan."""
from pathlib import Path
import sys
import ast
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
assert local('data/metadata/E905_preregistration.json').is_file()
assert not local('results/E905/v1/run').exists()
old=read('data/metadata/E902_code_freeze.json')
names=['E902_io.py','E902_producer.py','E902_reference.py','E902_extract.py',
    'E902_request.py','E902_pipeline.py','E902_owned_child.py','E902_reader.py',
    'qualify_E902.py','final_E902.py','prepare_E902_reading.py','record_E902_reading.py']
edits=[('E902','E905'),('Woodville','Millspaugh'),
    ('Medical botany','American medicinal plants'),('Medical botanists','American medicinal botanists'),
    (r'medical\s+botany',r'american\s+medicinal\s+plants'),('1851','1901'),('1850','1900'),
    ('VoynichAI bounded distinct botanical catalogue research','VoynichAI bounded Millspaugh catalogue research')]
rows=[]
for name in names:
    source='tools/'+name
    assert sha(source)==old['bindings'][source],source
    original=local(source).read_bytes()
    text=original.decode('utf8')
    for before,after in edits:
        text=text.replace(before,after)
    target='tools/'+name.replace('E902','E905')
    assert not local(target).exists()
    assert 'E902'not in text and 'Woodville'not in text
    ast.parse(text)
    with local(target).open('xb')as f:f.write(text.encode('utf8'))
    assert local(source).read_bytes()==original
    rows.append(dict(source=source,source_SHA256=sha(source),target=target,target_SHA256=sha(target)))
write('data/metadata/E905_implementation_derivation.json',dict(utc=now(),
    frozen_origin='data/metadata/E902_code_freeze.json',frozen_origin_SHA256=sha('data/metadata/E902_code_freeze.json'),
    transformations=[dict(before=a,after=b)for a,b in edits],files=rows,
    old_sources_unchanged=True,old_failed_freezer_not_copied=True,
    before_qualification_freeze_and_actual_query=True,no_network_or_actual_source=True))
print('E905 twelve new-scope adapters derived from exact frozen code; no old source changed.')
