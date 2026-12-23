"""Independent record checker; manual historical interpretation is not certified."""
from pathlib import Path
from datetime import datetime,timezone
import json,sys,hashlib,struct
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_reference import dimensions,reference_window
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
def main():
    b={}
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E786_{name}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
    q=read('results/E786/v1/qualification.json');assert q['status']=='PASS' and q['no_historical_selected_geometry_or_pixels']
    for c in q['geometry_cases']:
        args=[float(x) if isinstance(x,str) and x in ['inf','nan'] else x for x in c['arguments']]
        try:value=dimensions(*args)
        except ValueError:value=None
        assert value==c['expected']
    assert reference_window(q['valid_window'])==(317,341)
    typed=read('results/E786/v1/window_fixture_records_v2.json');assert typed['status']=='PASS' and typed['source_free'] and typed['original_sha256']==sha('results/E786/v1/qualification.json') and typed['scientific_window_gate_unchanged']
    for c in typed['typed_invalid_windows']:
        w=tuple(c['value']) if c['kind']=='tuple' else c['value']
        try:reference_window(w)
        except ValueError:pass
        else:raise AssertionError('invalidwindow')
    reg=read('data/metadata/E786_preregistration.json');cf=read('data/metadata/E786_code_freeze.json');pre=read('results/E786/v1/pre_render_geometry.json');render=read('results/E786/v1/render_freeze.json');a=read('results/E786/v1/render_audit.json');of=read('results/E786/v1/observation_freeze.json');decision=read('literature/notes/E786/reading_decision.json')
    assert stamp(q['utc'])<stamp(cf['utc'])<stamp(pre['utc'])<stamp(render['utc'])<stamp(a['utc'])<stamp(of['utc']) and pre['status']=='PASS_BEFORE_PIXELS' and a['status']=='PASS_BEFORE_VIEWS'
    assert reg['source_sha256']==sha(reg['source'])==render['source_sha256']==a['source_sha256'] and reg['selected_PDF_pages']==list(range(317,342)) and reg['dpi']==216
    assert pre['pagecount']==a['pagecount']==516 and pre['bodytext_extracted'] is False and pre['images_rendered'] is False
    assert pre['aggregate_predicted_RGB_bytes']==sum(r['expected'][0]*r['expected'][1]*3 for r in pre['geometry'])<=180*1024*1024
    assert render['child_ended'] and not render['timeout'] and render['returncode']==0 and render['command'][1:8]==['-f','317','-l','341','-r','216','-png'] and render['selected_PDF_pages']==reg['selected_PDF_pages']
    for p,h in of['bindings'].items():assert sha(p)==h,p;b[p]=h
    n=of['views'];assert n in [1,25] and decision['views']==n and type(decision['identity_admitted']) is bool
    if n==1:assert not decision['identity_admitted']
    else:assert decision['identity_admitted']
    assert decision['native_or_protected_body'] is False and decision['new_text_extractions']==0
    observations=[];last=stamp(a['utc'])
    for index,row in enumerate(a['geometry']):
        number=317+index;assert row['PDF_page']==number and row['path']==f'results/E786/v1/pages/page-{number}.png'
        box=row['media_box'];assert dimensions(box[2]-box[0],box[3]-box[1],row['rotation'],row['UserUnit'])==row['actual']==row['expected']
        body=(R/row['path']).read_bytes();assert body[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',body[16:24]))==row['actual'] and sha(row['path'])==row['sha256']
        if index>=n:continue
        intent=read(f'literature/notes/E786/view_{number}_intent.json');ret=read(f'results/E786/v1/view_{number}_return.json');obs=read(f'literature/notes/E786/observation_{number}.json')
        assert intent['PDF_page']==ret['PDF_page']==obs['PDF_page']==number and intent['path']==ret['path']==obs['path']==row['path'] and intent['sha256']==ret['sha256']==obs['sha256']==row['sha256']
        assert last<stamp(intent['utc'])<=stamp(ret['utc'])<=stamp(obs['utc'])<stamp(of['utc']);last=stamp(obs['utc'])
        assert intent['detail_requested']==ret['detail_returned']=='original' and obs['reading_status'] in ['READABLE','PARTIAL','UNREAD'] and obs['native_or_protected_body'] is False
        assert obs['printed_page_label'] is None or type(obs['printed_page_label']) is str
        for literal in obs['visible_literals']:assert type(literal['text']) is str and literal['confidence'] in ['HIGH','MEDIUM','UNCERTAIN']
        assert all(type(x) is str for x in obs['observations']+obs['inferences']+obs['unknowns']) and type(obs['rule_evidence']) is list and type(obs['witness_evidence']) is list
        observations.append(dict(PDF_page=number,printed_page_label=obs['printed_page_label'],reading_status=obs['reading_status'],rule_entries=len(obs['rule_evidence']),witness_entries=len(obs['witness_evidence'])))
    actual=[o['printed_page_label'] for o in observations];expected=[str(x) for x in range(303,328)]
    assert decision['observed_printed_labels']==actual and decision['pagination_status']==('OBSERVED_FULL_SEQUENCE' if actual==expected else 'PARTIAL_OR_CONFLICTING')
    assert decision['operational_encoder_status'] in ['NOT_READY','PROVISIONAL_SOURCE_SPECIFICATION_UNTESTED'] and type(decision['missing_requirements']) is list
    for tag in ['registration_v1','qualification_v1','window_records_v2','freeze_v1','geometry_v1','render_v1','render_audit_v1','observations_freeze_v1']:
        g=read(f'logs/storage_resume_2026_10_03/E786_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert render['parent_pid']==read('logs/storage_resume_2026_10_03/E786_render_v1_guard.json')['worker_pid'] and read('logs/E786_renderer_start.json')['pid']==render['pid']
    assert pre['parent_pid']==read('logs/storage_resume_2026_10_03/E786_geometry_v1_guard.json')['worker_pid']
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_READING_RECORD',P0='PASS_SCOPED_EXECUTION_RECORD',checked_bindings=len(b),rendered_PDF_pages=reg['selected_PDF_pages'],views=observations,identity_admitted_single_observer=decision['identity_admitted'],pagination_status=decision['pagination_status'],operational_encoder_status=decision['operational_encoder_status'],source_role='Unblinded known-script historical DEVELOPMENT, previouslyfullmachineexposed',new_text_extractions=0,network_requests=0,native_or_protected_body=False,producer_imports=False,external_peer_review=False,limits='Source/range/geometry/hash/chronology/manual-record preservation, not reading accuracy, physical collation or historical truth')
    with (R/'results/E786/v1/independent_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(dict(status=out['status'],checked_bindings=len(b),views=len(observations),pagination_status=out['pagination_status'],encoder_status=out['operational_encoder_status'])))
if __name__=='__main__':main()
