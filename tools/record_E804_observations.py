from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E804_io as io
from tools.E804_reference import payload
a=io.read('results/E804/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['checked_bindings']==642 and a['network_starts']==2 and a['entity_bytes']==64945
p=io.read('results/E804/v1/catalogue_reading/plan.json');assert p['ready'] and p['characters']==23318 and len(p['chunks'])==4
t,reason=payload(io.read(io.BASE+'/ledger.json'));assert reason is None and ''.join(io.local(c['path']).read_text(encoding='utf8') for c in p['chunks'])==t
assert hashlib.sha256(t.encode()).hexdigest()==p['payload_sha256']
for n,c in enumerate(p['chunks']):
 assert io.read(f'results/E804/v1/catalogue_reading/view_{n:03d}.json')['chunk']==c
 g=io.read(f'logs/storage_resume_2026_10_03/E804_metadata_view_{n:03d}_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert len(list(io.local('results/E804/v1/catalogue_reading').glob('view_*.json')))==4
records=[]
for r in a['requests']:
 x=r['analysis'];m=x['raw_metadata'];pdf=x['pdf_like_files'];assert r['HTTP_status']==200 and x['P2']=='ITEM_METADATA_SCHEMA_ONLY' and x['P3']=='PDF_FILE_RECORDS_ONLY' and len(pdf)==1 and pdf[0]['index']==1
 assert all(v['state']=='MISSING' for v in x['item_flags'].values()) and pdf[0]['private_flag']['state']=='MISSING' and x['rights_fields']=={}
 records.append(dict(index=r['index'],identifier=x['identifier'],entity_bytes=r['entity_bytes'],metadata_date=m['date'],metadata_catalog_number=m.get('collection-catalog-number'),metadata_imagecount=m.get('imagecount'),metadata_source=m.get('source'),metadata_copies=m.get('copies'),metadata_language=m.get('language'),metadata_notes=m.get('notes'),all_files_count=len(x['all_files']),PDF_record=pdf[0],item_flags=x['item_flags'],rights_fields=x['rights_fields']))
assert records[0]['PDF_record']['raw']['size']=='67216752' and records[1]['PDF_record']['raw']['size']=='34202185'
out=dict(utc=io.now(),metadata_read_once_after_terminal_independent_audit=True,chunks=4,characters=23318,records=records,
 observations=['Both exact selected item IDs agree with their returned metadata identifiers; each has one PDF-like file at index1.',
 'Source metadata dates1602and1638, catalog numbers25744aand25746.5, imagecounts105and49, distinct microfilm canisters and public ingest dates stay separate.',
 'The1638 notes field reports four engraved example pages dated20Aug1634 at the end; no plate or printed date was viewed.',
 'All inspected item restriction flags and PDF private flags are MISSING; rights/license fields are absent.'],
 inferences=['The file inventories provide literal file records/checksums and resource estimates for a separately registered byte-readiness question.'],
 limitations=['Missing flags are not proof of public access, rights or permission to bypass restrictions.',
 'No PDF was selected for acquisition or download URL constructed within E804.',
 'Source imagecounts are metadata, not independently verified PDF page counts or complete physical collation.',
 'MiddleEnglish/OCRscript labels, microfilm/copies fields and source catalog numbers do not authenticate linguistic classification, physical copy identity or unchanged rules.',
 'Catalogue title/creator/date and the1634plate note are not original title-page/sign/rule readings.'],
 source_role='Two distinct digitizer item metadata records DEVELOPMENT only',file_or_original_book_or_rules_read=False,
 next_step='Choose and register a specific file-readiness scope outside E804 with exact source lineage, history/access gates, checksum/resource caps and stop rules.',
 no_language_key_translation_or_decipherment=True)
io.write('results/E804/v1/manual_metadata_observations.json',out);print(json.dumps(dict(records=2,PDF_records=2,read_characters=23318,restriction_states='MISSING_NOT_PUBLIC_PROOF',book_files_requested=0)))
