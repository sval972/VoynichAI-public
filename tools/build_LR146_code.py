"""Derive a fresh qualified single-open pipeline; never execute old-scope tools."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
assert (R/'data/metadata/LR146_preregistration.json').is_file()
names=['LR145_io.py','LR145_policy.py','LR145_reference.py','prepare_LR145_record.py',
 'qualify_LR145.py','audit_LR145_final.py','freeze_LR145_code.py','freeze_LR145_evidence.py']
changes=[('LR145','LR146'),('https://searcharchives.bl.uk/catalog/040-002039448','https://zdb-katalog.de/'),
 ('explicit_identifier','explicit_ZDB_identifier'),
 ('relevant_item_title_and_incipit','periodical_catalogue_purpose'),
 ('record_specific_digitised_context','public_search_or_documentation_context'),
 ('RECORD_IDENTITY_ONLY','CATALOGUE_GATEWAY_METADATA_ONLY'),
 ('LITERAL_RECORD_PUBLIC_POINTER_ONLY','LITERAL_PUBLIC_SEARCH_OR_DOCUMENTATION_POINTER_ONLY'),
 ('PASS_SCOPED_LITERAL_ARUNDEL_RECORD','PASS_SCOPED_ZDB_GATEWAY_RECORD'),
 ('Previously search exposed','Domain previously search exposed; root is constructed navigation'),
 ('previously search exposed','domain previously search exposed; root constructed navigation'),
 ('21e40daaa','5790b7f40'),
 ('Arundel MS 165. Notarial art. Incipit Example. Digitised Content: https://bl.uk/digitised/example',
  'ZDB. Periodical catalogue. Search documentation: https://zdb-katalog.de/help'),
 ('https://bl.uk/digitised/example','https://zdb-katalog.de/help'),
 ("[('IDENTIFIER','Arundel MS 165'),('ITEM_TITLE','Notarial art'),('INCIPIT','Example')]",
  "[('IDENTIFIER','ZDB'),('CATALOGUE_PURPOSE','Periodical catalogue')]"),
 ("('DIGITISED_CONTEXT','Digitised Content:')","('DIGITISED_CONTEXT','Search documentation:')"),
 ("required+=['ITEM_TITLE','INCIPIT']","required+=['CATALOGUE_PURPOSE']"),
 ("{'ITEM_TITLE','INCIPIT'}<=roles","{'CATALOGUE_PURPOSE'}<=roles")]
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8')
 for old,new in changes:s=s.replace(old,new)
 target=R/'tools'/name.replace('LR145','LR146')
 with target.open('x',encoding='utf8',newline='\n') as f:f.write(s)
print('Generated eight LR146 modules; no source access or old-scope mutation')
