from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP006_io as io
from tools.OP006_contract import collect
def main():
    io.verify();assert not (io.R/io.INDEX).exists();reg=io.read('data/metadata/OP006_preregistration.json');manifests=[(s,io.read('results/'+s+'/report_artifact_manifest.json')) for s in reg['closed_scopes']];manifests.append(('E800_SOURCE_HISTORY_CORRECTION',io.read('results/E800/source_history_correction_manifest_v2.json')));metadata=collect(manifests);documents=[];total=0
    for d in metadata['documents']:
        assert io.sha(d['path'])==d['sha256'];b=(io.R/d['path']).read_bytes();b.decode('utf8');total+=len(b);documents.append(dict(**d,bytes=len(b)))
    if total>16*1024*1024:raise ValueError('document input bound')
    first=io.read('data/metadata/E755_preregistration.json');a=io.read('data/metadata/E755_exposure_log.json');b=io.read('data/metadata/E756_exposure_log.json');c=io.read('data/metadata/E801_exposure_log_v2.json');proof=io.read('results/E801/v1/source_history_reconciliation_v2.json');assert proof['raw_bytes_equal'] and proof['E801_new_distinct_pages']==0
    known=dict(source_id='JOHNEN_1917_MGH',exact_URLs=[first['exact_url']],recorded_sha256=a['source_sha256'],raw_paths=[a['source'],'data/raw/external_methods/E800/00_entity.bin'],page_count=41,identity_report='reports/E755_MGH_SCAN_IDENTITY_REPORT.md',rule_readiness_report='reports/E756_JOHNEN_HISTORICAL_RULE_READING_REPORT.md',latest_correction_report='reports/E800_LITERAL_MGH_PDF_ADMISSION_REPORT_v2.md',exposure_events=[dict(scope='E755',PDF_pages=a['PDF_pages_viewed_once'],DPI=144),dict(scope='E756',PDF_pages=b['PDF_pages_viewed_once'],DPI=144),dict(scope='E801',PDF_pages=c['PDF_pages_viewed_once_within_E801'],DPI=216)],no_independent_witness_or_pristine_claim=True)
    index=dict(utc=io.now(),schema='OP006_SOURCE_HISTORY_V1',coverage=dict(closed_scopes=reg['closed_scopes'],manifest_count=len(manifests),report_protocol_documents=len(documents),document_bytes_read=total,raw_bindings_are_recorded_hashes_not_fresh_body_checks=True,only_reconciled_exposure_ledger='Johnen E755/E756/E801',coverage_incomplete_for_whole_repository=True),documents=documents,raw_bindings=metadata['raw_bindings'],known_sources=[known],source_history_corrections={s:dict(path='results/'+s+'/v1/source_history_correction_v2.json',P0=io.read('results/'+s+'/v1/source_history_correction_v2.json')['P0']) for s in ['E800','E801']},raw_bodies_or_corpus_or_images_opened=False,network_calls=0)
    io.write(io.INDEX,index);io.write(io.B+'/index_build.json',dict(utc=io.now(),index_path=io.INDEX,index_sha256=io.sha(io.INDEX),documents_read=[dict(path=d['path'],sha256=d['sha256'],bytes=d['bytes']) for d in documents],raw_body_reads=0,network_calls=0,source_scope='Manifest metadata and named report/protocol Markdown only'))
    print(json.dumps(dict(manifests=len(manifests),documents=len(documents),raw_recorded_bindings=len(metadata['raw_bindings']),document_bytes=total,index_bytes=(io.R/io.INDEX).stat().st_size)))
if __name__=='__main__':main()
