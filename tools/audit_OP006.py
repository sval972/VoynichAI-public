"""Separate metadata-only index/lookup reconstruction; no producer imports or raw-body reads."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.OP006_reference import collect,lookup
B='results/OP006/v1';INDEX='data/metadata/OP006_source_history_index.json'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/OP006_'+name+'.json')['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/OP006_preregistration.json');index=read(INDEX);scopes=reg['closed_scopes'];manifests=[(s,read('results/'+s+'/report_artifact_manifest.json')) for s in scopes]+[('E800_SOURCE_HISTORY_CORRECTION',read('results/E800/source_history_correction_manifest_v2.json'))];selected=collect(manifests);texts={};documents=[];total=0
    for d in selected['documents']:
        b=(R/d['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==d['sha256'];texts[d['path']]=b.decode('utf8');total+=len(b);documents.append(dict(**d,bytes=len(b)));bindings[d['path']]=d['sha256']
    assert total<=16*1024*1024 and index['documents']==documents and index['raw_bindings']==selected['raw_bindings'];assert index['raw_bodies_or_corpus_or_images_opened'] is False and index['network_calls']==0
    coverage=dict(closed_scopes=scopes,manifest_count=len(manifests),report_protocol_documents=len(documents),document_bytes_read=total,raw_bindings_are_recorded_hashes_not_fresh_body_checks=True,only_reconciled_exposure_ledger='Johnen E755/E756/E801',coverage_incomplete_for_whole_repository=True);assert coverage==index['coverage']
    old=read('data/metadata/E755_preregistration.json');a=read('data/metadata/E755_exposure_log.json');b=read('data/metadata/E756_exposure_log.json');c=read('data/metadata/E801_exposure_log_v2.json')
    known=dict(source_id='JOHNEN_1917_MGH',exact_URLs=[old['exact_url']],recorded_sha256=a['source_sha256'],raw_paths=[a['source'],'data/raw/external_methods/E800/00_entity.bin'],page_count=41,identity_report='reports/E755_MGH_SCAN_IDENTITY_REPORT.md',rule_readiness_report='reports/E756_JOHNEN_HISTORICAL_RULE_READING_REPORT.md',latest_correction_report='reports/E800_LITERAL_MGH_PDF_ADMISSION_REPORT_v2.md',exposure_events=[dict(scope='E755',PDF_pages=a['PDF_pages_viewed_once'],DPI=144),dict(scope='E756',PDF_pages=b['PDF_pages_viewed_once'],DPI=144),dict(scope='E801',PDF_pages=c['PDF_pages_viewed_once_within_E801'],DPI=216)],no_independent_witness_or_pristine_claim=True)
    assert index['known_sources']==[known];proof=read('results/E801/v1/source_history_reconciliation_v2.json');assert proof['raw_bytes_equal'] and proof['E801_new_distinct_pages']==0
    for s in ['E800','E801']:assert index['source_history_corrections'][s]==dict(path='results/'+s+'/v1/source_history_correction_v2.json',P0=read('results/'+s+'/v1/source_history_correction_v2.json')['P0'])
    build=read(B+'/index_build.json');assert build['index_sha256']==sha(INDEX) and build['raw_body_reads']==build['network_calls']==0 and build['documents_read']==[dict(path=d['path'],sha256=d['sha256'],bytes=d['bytes']) for d in documents]
    results={}
    for name,key in [('known','fixed_positive_lookup'),('unmatched','fixed_unmatched_lookup')]:
        out=read(B+'/'+name+'_lookup.json');expected=lookup(index,reg[key],texts);assert all(out[k]==v for k,v in expected.items()) and out['index_path']==INDEX and out['index_sha256']==sha(INDEX) and out['metadata_only'] and out['raw_body_reads']==0
        receipt=read(B+'/'+name+'_lookup_receipt.json');assert receipt['query']==reg[key] and receipt['output']==B+'/'+name+'_lookup.json' and receipt['output_sha256']==sha(receipt['output']) and index['utc']<=build['utc']<receipt['utc'];results[name]=out['status']
    assert read('data/metadata/OP006_code_freeze.json')['utc']<index['utc']
    for tag in ['OP006_registration_v1','OP006_qualification_v1','OP006_freeze_v1','OP006_index_build_v1','OP006_fixed_lookups_v1']:
        g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
    for folder in [R/B]:
        for p in folder.rglob('*'):
            if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    bindings[INDEX]=sha(INDEX);out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_SOURCE_HISTORY_METADATA',P0='PASS_SCOPED_PROVENANCE',closed_scopes=len(scopes),manifests=len(manifests),documents=len(documents),raw_recorded_bindings=len(selected['raw_bindings']),known_ledger_sources=1,fixed_lookup_statuses=results,raw_body_reads=0,network_calls=0,native_or_protected_body_reads=0,no_novelty_or_pristine_certification=True,old_E800_E801_partials_unchanged=True,bindings=bindings,checked_bindings=len(bindings),external_review=False)
    with (R/B/'independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','closed_scopes','manifests','documents','raw_recorded_bindings','fixed_lookup_statuses','checked_bindings']}))
if __name__=='__main__':main()
