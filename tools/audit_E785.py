"""Reconstruct preserved derived text and scope; never rerun source extraction."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E785_reference import reference_locate,reference_candidates,reference_encoding
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
def main():
    b={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E785_{name}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    reg=read('data/metadata/E785_preregistration.json');freeze=read('data/metadata/E785_code_freeze.json');q=read('results/E785/v1/qualification.json');runtime=read('results/E785/v1/runtime_qualification.json')
    assert q['status']=='PASS' and q['source_free'] and q['no_historical_text_extraction'] and len(q['locator_fixtures'])==22 and runtime['status']=='PASS' and runtime['no_historical_source_read'] and len(runtime['actual_installed_API_checks'])==3
    for f in q['locator_fixtures']:
        actual=reference_locate(f['text']);assert actual==f['producer']==f['independent'] and [a['line_index'] for a in actual]==f['expected_line_indices']
    for f in q['selection_cases']:assert reference_candidates(f['rows'])==f['expected']
    caps=read('results/E785/v1/caps_qualification.json');assert caps['status']=='PASS' and caps['source_free'] and len(caps['fixtures'])==10
    for f in caps['fixtures']:
        expr=f['expression'];text=expr['literal'] if 'literal' in expr else expr['repeat']*expr['count'];result=reference_encoding(text,f['remaining']);assert result['status']==f['expected_status'] and hashlib.sha256(result['body']).hexdigest()==f['expected_body_sha256']
        serialized={k:v for k,v in result.items() if k!='body'};serialized['body_hex']=result['body'].hex();assert serialized==f['result']
    base='results/E785/v1/run';parent=read(base+'/parent_start.json');s=read('logs/E785_extraction_supervisor.json');summary=read(base+'/summary.json')
    assert stamp(q['utc'])<stamp(freeze['utc'])<stamp(parent['utc']) and s['child_ended'] and summary['all_children_ended'] and s['parent_pid']==parent['pid']
    for name in ['stdout','stderr']:
        v=s[name];assert sha(v['path'])==v['sha256'] and (R/v['path']).stat().st_size==v['bytes']
    child=read(base+'/child_start.json');assert child['parent_pid']==parent['pid'] and child['source']==reg['source'] and child['source_sha256']==sha(reg['source'])==reg['source_sha256'] and child['planned_pages']==list(range(1,517)) and child['version']==runtime['version']
    intents=sorted((R/base).glob('page_*_intent.json'));assert len(intents)<=516
    receipts=[];total=0;partial_receipt=None;previous=stamp(child['utc'])
    for number,path in enumerate(intents,1):
        assert path.name==f'page_{number:03d}_intent.json';intent=read(path.relative_to(R).as_posix());assert intent['PDF_page']==number and intent['source']==reg['source'] and intent['body_extraction_attempt'] and previous<=stamp(intent['utc'])
        rp=R/base/f'page_{number:03d}_receipt.json'
        if not rp.exists():partial_receipt=dict(PDF_page=number,reason='RECEIPT_NOT_WRITTEN');assert number==len(intents);break
        try:r=read(rp.relative_to(R).as_posix())
        except (ValueError,UnicodeError):partial_receipt=dict(PDF_page=number,reason='UNREADABLE_PARTIAL_RECEIPT');assert number==len(intents);break
        assert r['PDF_page']==number and stamp(intent['utc'])<=stamp(r['utc']);previous=stamp(r['utc']);body=b''
        if r['body_path']:
            assert r['body_path']==base+f'/text/page-{number:03d}.utf8.bin';body=(R/r['body_path']).read_bytes();assert sha(r['body_path'])==r['sha256'] and len(body)==r['retained_bytes']<=262144
        else:assert r['retained_bytes']==0 and r['sha256'] is None
        total+=len(body);assert total<=33554432
        if r['status'] in ['COMPLETE','EMPTY']:
            text=body.decode('utf8');assert r['body_path'] and r['full_UTF8_bytes']==len(body) and r['full_UTF8_sha256']==r['sha256'] and r['returned_codepoints']==len(text) and r['error'] is None
            assert (r['status']=='EMPTY')==(len(body)==0) and r['matches']==reference_locate(text)
            for hit in r['matches']:assert text[hit['start']:hit['end']]==hit['literal'] and len(hit['context'])<=12
        else:
            assert r['status'] in ['ENCODING_ERROR_STOP','BYTE_CAP_STOP','EXTRACTION_EXCEPTION_STOP'] and not r['matches'] and number==len(intents)
            if r['status']=='BYTE_CAP_STOP':assert r['full_UTF8_bytes']>len(body)
            partial_receipt=dict(PDF_page=number,reason=r['status'])
        receipts.append(r)
    candidates=reference_candidates(receipts);complete=False
    if summary['worker_summary_present']:
        w=read(base+'/worker_summary.json');assert w['rows']==receipts and w['attempted_pages']==list(range(1,len(intents)+1)) and w['retained_bytes']==total and w['candidates']==candidates and w['source_sha256_after']==sha(reg['source']) and w['bodytext_extractions']==len(intents) and w['image_views']==w['network_requests']==0 and not w['native_or_protected_body']
        complete=bool(w['complete'] and not s['timeout'] and s.get('returncode')==0)
        if complete:assert len(receipts)==516 and not partial_receipt and w['stop_reason'] is None
    assert summary['status']==('COMPLETE_LOCATOR_ONLY' if complete else 'PARTIAL_CHECKPOINT') and summary['candidates']==(candidates if summary['worker_summary_present'] else None) and summary['image_views']==summary['network_requests']==0 and not summary['native_or_protected_body']
    for tag in ['registration_v1','qualification_v1','caps_qualification_v1','freeze_v1','pipeline_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E785_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert read('logs/storage_resume_2026_10_03/E785_pipeline_v1_guard.json')['worker_pid']==parent['pid']
    raw_inventory=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p.relative_to(R).as_posix())) for p in sorted((R/base).rglob('*')) if p.is_file()]
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_TEXT_RECORDS',checked_bindings=len(b),complete_sweep=complete,attempted_pages=list(range(1,len(intents)+1)),completed_receipts=len(receipts),retained_text_bytes=total,partial_receipt=partial_receipt,candidates=candidates,P1='NONEMPTY_TEXT_PRESENT' if total else 'NO_NONEMPTY_TEXT',P2='PROVISIONAL_HEADING_LOCATOR' if candidates else 'NO_FROZEN_HEADING_CANDIDATE',source_role='Full known-script journal embedded-layer DEVELOPMENT; not just target article',machine_exposed_known_script_pages=len(intents),new_distinct_visual_pages=0,image_views=0,network_requests=0,native_or_protected_body=False,raw_inventory=raw_inventory,producer_imports=False,source_extraction_rerun=False,external_peer_review=False,limits='Stored text/heading offsets/range/budgets/chronology only, not OCR accuracy, printed page identity or an independent historical witness')
    with (R/'results/E785/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['status','checked_bindings','complete_sweep','completed_receipts','retained_text_bytes','candidates']}))
if __name__=='__main__':main()
