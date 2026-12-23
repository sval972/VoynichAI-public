from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E798/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_BANDINI_DIGITIZER_METADATA' and a['checked_bindings']==156 and a['actual_network_starts']==4 and a['entity_bytes']==14761 and not a['qualified_volume2_metadata_lead'] and a['fixed_direct_Bandini_lookup_closed']
assert [r['analysis']['numFound'] for r in a['requests'][:2]]==[0,7] and all(r['HTTP_status']==200 for r in a['requests'])
assert a['selection']['selected_identifiers']==['bub_gb_bDfhShEAeJIC','bub_gb_B7csBtTrU_kC']
first=a['requests'][2]['analysis'];assert first['checks']['explicit_two'] and not first['checks']['no_explicit_other_volumes']
f=first['pdf_like_files'][0];assert f['index']==3 and f['raw']['name']=='bub_gb_bDfhShEAeJIC.pdf' and f['raw']['size']=='9992965' and f['raw']['md5']=='f1b93774d8e63606e489ecea3352aae4'
plan=read('results/E798/v1/index_reading/plan.json');assert plan['ready'] and plan['characters']==27753 and len(plan['chunks'])==4 and sha(plan['source_index_path'])==plan['source_index_sha256']
parts=[]
for i,c in enumerate(plan['chunks']):
    assert c['index']==i and c['start_character']==i*8000 and c['end_character']==c['start_character']+c['characters'];raw=(R/c['path']).read_bytes();assert sha(c['path'])==c['sha256'] and len(raw.decode())==c['characters']
    receipt=read(f'results/E798/v1/index_reading/view_{i:03d}.json');assert receipt['chunk']==c and datetime.fromisoformat(receipt['utc'])>datetime.fromisoformat(a['utc'])
    log=f'logs/storage_resume_2026_10_03/E798_ledger_view_{i:02d}_v1.log';assert (R/log).read_text()==raw.decode()+'\n'
    g=read(log.replace('.log','_guard.json'));assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];parts.append(raw.decode())
text=''.join(parts);assert len(text)==27753 and hashlib.sha256(text.encode()).hexdigest()==plan['index_payload_sha256'] and json.loads(text)==read(plan['source_index_path'])
for tag in ['independent_audit_v1','ledger_prepare_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E798_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
obs=dict(utc=datetime.now(timezone.utc).isoformat(),manual_read_after_terminal_audit=True,chunks=4,characters=27753,query_totals=[0,7],selected_identifiers=a['selection']['selected_identifiers'],first_metadata_has_Tomus1_and_Tomus2=True,series_vs_individual_volume='UNVERIFIED',first_pdf_record=f,first_imagecount='437',first_image_archive_filecount='436',difference_interpretation='UNKNOWN',second_holding_Italian_1778_metadata_only=True,catalogue_body_unread=True,original_manuscript_images_unread=True)
with (R/'results/E798/v1/manual_metadata_observations.json').open('x',encoding='utf8') as out:json.dump(obs,out,indent=2);out.write('\n')
x=dict(actual_GETs=4,entity_bytes=14761,query_totals=[0,7],metadata_records=2,qualified_volume2_metadata_lead=False,fixed_direct_Bandini_lookup_family_closed=True,source_role='Catalogue/holding metadata DEVELOPMENT only',manual_ledger_read_after_audit=True,reading_chunks=4,reading_characters=27753,PDF_or_file_downloads=0,original_page_or_image_reads=0,native_or_protected_body=False,source_absence_claim=False,witness_or_full_encoder_verified=False,all_owned_children_ended=True,external_peer_review=False)
with (R/'data/metadata/E798_exposure_log.json').open('x',encoding='utf8') as out:json.dump(x,out,indent=2);out.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E798_{name}.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E798').rglob('*') if p.is_file()]
note='E798 CLOSED:4GET/HTTP200/14761completeJSONbytes; querytotals0/7,2metadataIDs. First bub_gb_bDfhShEAeJIC has Tomus1+Tomus2 title/1775metadata/9992965byte PDF MD5f1b93774… SHA1166d7d03…; frozen no-other-volume gate fails, series-vs-volume UNVERIFIED. Second1778Italian metadata lacks twohint. BothP3NOT_READY_OR_UNKNOWN; registered stop CLOSES fixed direct Bandini lookup/no queryvariants/absenceclaim.156-binding auditPASS/guards clean/allownedchildrenended, completeledgerreadonce4chunks/27753chars. ZeroPDF/body/image/native/protectedaccess. Next separately register firstliteral scan acquisition+fixedfrontmatter identity test; E798 unchanged.'
print(seal('E798','reports/E798_BANDINI_DIGITIZER_METADATA_REPORT.md',note,paths,'Negative frozen volume gate with literal candidate file metadata; no scan/body acquisition or identity adoption',b))
