from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E168/v1');assert not (O/'report_validation.json').exists();t=load(O/'report_tables.json');S=load(O/'source_summaries.json');text=Path('reports/E168_LITERAL_EXPORT_REPORT.md').read_text(encoding='utf-8');groups=['fit01','fit02','fit03','fit04'];assert t['source_rows']==[[z['source'],str(z['lines']),str(z['strings']),str(z['decoded_codepoints']),str(z['eligible_lines']),str(z['candidate_lines']),str(z['outside_occurrences'])] for z in S];raw={g:load(O/(g+'_inventory.json')) for g in groups};outside=sorted({z['codepoint'] for g in groups for z in raw[g]['inventory'] if not z['declared']});expected=[]
for n in outside:
 fact=next(z for g in groups for z in raw[g]['inventory'] if z['codepoint']==n);counts=[sum(z['count'] for z in raw[g]['inventory'] if z['codepoint']==n) for g in groups];expected.append([fact['label'],fact['unicode_name'],fact['category']]+list(map(str,counts)))
assert expected==t['outside_rows'] and t['candidate_lines']==len(load(O/'candidate_rows.json'))
for name in ('source','outside'):
 assert t[name+'_header'] in text
 for row in t[name+'_rows']:assert text.count('| '+' | '.join(row)+' |')==1
assert '## Plain-language explanation' in text and load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha('reports/E168_LITERAL_EXPORT_REPORT.md'),source_table_numeric_cells=24,outside_table_numeric_cells=4*len(outside),table_rows=4+len(outside),candidate_references_verified=len(load(O/'candidate_rows.json'))));print(load(O/'report_validation.json'))
