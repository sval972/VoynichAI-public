from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['read_E803_ledger.py','view_E803_next.py']:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E803','E804').replace('PASS_SCOPED_WILLIS_PRIMARY_CATALOGUE_RECORDS','PASS_SCOPED_WILLIS_ITEM_METADATA_RECORDS')
 with (R/'tools'/name.replace('E803','E804')).open('x',encoding='utf8',newline='\n') as f:f.write(s)
print('E804 complete-ledger reader generated; bound supplied by frozen E804 contract')
