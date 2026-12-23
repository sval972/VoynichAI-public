from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E803_io as io
from tools.E803_reference import payload
a=io.read('results/E803/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_WILLIS_PRIMARY_CATALOGUE_RECORDS' and a['P0']=='PASS_SCOPED_PROVENANCE' and a['checked_bindings']==554 and a['entity_bytes']==1814
plan=io.read('results/E803/v1/catalogue_reading/plan.json');assert plan['ready'] and plan['characters']==3584 and len(plan['chunks'])==1
view=io.read('results/E803/v1/catalogue_reading/view_000.json');assert view['chunk']==plan['chunks'][0]
for tag in ['OP_E803_final_audit_v1','E803_read_plan_v1','E803_catalogue_view_000_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
ledger=io.read(io.BASE+'/ledger.json');t,why=payload(ledger);assert why is None and io.local(plan['chunks'][0]['path']).read_text(encoding='utf8')==t
analysis=ledger['analysis'];assert analysis['numFound']==6 and len(analysis['records'])==6 and [r['index'] for r in analysis['records'] if r['selected_here']]==[0,1]
selected=[dict(row=r['index'],identifier=r['identifier'],raw_metadata=r['raw']) for r in analysis['records'] if r['selected_here']]
out=dict(utc=io.now(),metadata_read_once_after_terminal_independent_audit=True,chunks=1,characters=3584,numFound=6,returned_records=6,selected=selected,
 source_role='Primary digitizer catalogue metadata DEVELOPMENT only',physical_book_or_rules_read=False,
 observations=['All six returned rows meet the frozen lexical title/explicit-John-Willis creator conditions; rows0 and1 are the first two distinct identifiers.',
 'Selected source metadata dates the records1602 and1638. Other rows are1632,1621school-maister,1644and1622; they remain separate and unselected.',
 'The echoed query, requested fields, identifier sort, rows50 and start0 agree with the frozen request.'],
 inferences=['The source now supplies exact literal item identifiers suitable for a separately registered item-metadata check.'],
 limitations=['Catalogue author/date/title fields are not authenticated printed title-page observations.',
 'No physical copy identity, edition number, completeness, PDF availability, rights/access or actual operational rules verified.',
 'Same provider and related editions are not independent witnesses to one unchanged system.',
 'The unusual1641-1700 identifier prefix paired with source date1622 remains verbatim; no date or identifier repair.'],
 next_step='Register bounded item metadata for exactly the two selected literal IDs; no additional catalogue query, paging or book-file request in E803.',
 no_language_key_meaning_or_decipherment=True)
io.write('results/E803/v1/manual_metadata_observations.json',out)
print(json.dumps(dict(records=6,selected_rows=[0,1],metadata_dates=[1602,1638],book_files_requested=0,full_encoder='NOT_READY')))
