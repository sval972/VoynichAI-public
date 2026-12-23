"""Independent literal character-walk and frozen scope/provenance audit."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,struct,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E777_reference_checks import reference_signals
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for n in ['preregistration','code_freeze','manual_freeze']:
    for p,h in read(f'data/metadata/E777_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/E777_preregistration.json');q=read('results/E777/v1/qualification.json');m=read('results/E777/v1/manual_observations.json');t=read('results/E777/v1/text/summary.json')
assert q['status']=='PASS' and q['literal_cases']==24 and q['invalid_selection_controls']==8 and q['path_controls']==5 and q['before_views_and_source_text']
for f in q['literal_fixtures']:
    got=reference_signals(f['text']);assert got==f['independent']==f['producer'] and [(x['number'],x['word']) for x in got]==[tuple(e) for e in f['expected']]
assert [p['touched'] for p in q['selection_positive_traps']]==[[0],[1],[2]]
assert [p['touched'] for p in q['plumber_selection_traps']]==[[1],[2],[3]] and q['plumber_invalid_index_controls']==6
rq=read('results/E777/v1/runtime_qualification.json');assert rq==q['runtime'] and rq['status']=='PASS'
assert rq['synthetic_markers']==['TRAP_A','TRAP_B','TRAP_C'] and len(rq['synthetic_page_checks'])==6
for row in rq['synthetic_page_checks']:
    i=row['page']-1;assert row['tool'] in ['pypdf','pdfplumber'] and rq['synthetic_markers'][i] in row['text']
    assert all(m not in row['text'] for j,m in enumerate(rq['synthetic_markers']) if j!=i)
assert sha(rq['fixture_path'])==rq['fixture_sha256']

assert (R/'results/E777/v1/qualification_paths/occupied.txt').read_bytes()==b'EXCLUSIVE_FIXTURE'
assert len(m['notes'])==2 and not m['independent_blind_reader'] and m['before_source_text'] and m['no_source_or_observer_error_attribution']
assert len(list((R/'results/E777/v1/manual_notes').glob('*.json')))==2
prev=stamp(read('data/metadata/E777_code_freeze.json')['utc'])
assert stamp(q['utc'])<prev
for c,n in zip(reg['cases'],m['notes']):
    assert n['id']==c['id'] and n['PDF_page']==c['PDF_page'] and n['image']==c['image'] and n['views_in_E777']==1 and n['unblinded_repeat']
    assert prev<stamp(n['recorded_utc'])<stamp(m['utc']);prev=stamp(n['recorded_utc'])
    assert set(n['readings'])==({'60'} if c['id']=='Mentz1931' else {'60','64'}) and all(isinstance(x,str) and x for x in n['readings'].values())
    raw=(R/c['image']).read_bytes();assert list(struct.unpack('>II',raw[16:24]))==n['source_dimensions']==c['image_dimensions']
    r=read(c['render_freeze']);a=read(c['render_audit']);assert r['source_sha256']==sha(c['source']) and r['files'][c['image']]['sha256']==sha(c['image']) and a['status']=='PASS'
    g=next(x for x in a['geometry'] if x['PDF_page']==c['PDF_page']);assert g['actual']==c['image_dimensions']
    if n['full_page_visible']:
        assert n['delivered_dimensions'] and all(0<y<=x for x,y in zip(n['source_dimensions'],n['delivered_dimensions']))
    else:assert 'UNKNOWN' in n['readings'].values()
assert stamp(read('data/metadata/E777_manual_freeze.json')['utc'])>stamp(m['utc'])
stages=[json.loads(x) for x in (R/'results/E777/v1/text/stages.jsonl').read_text().splitlines()]
guard=read('logs/storage_resume_2026_10_03/E777_text_pipeline_v1_guard.json')
assert stages[0]['stage']=='parent_started' and stages[-1]['stage']=='pipeline_finished' and stages[0]['pid']==guard['worker_pid']
assert stamp(read('data/metadata/E777_manual_freeze.json')['utc'])<stamp(stages[0]['utc'])
assert [stamp(s['utc']) for s in stages]==sorted(stamp(s['utc']) for s in stages)
records=t['records'];assert len(records)==t['attempts']==4 and t['all_children_ended'] and t['manual_before_text'] and t['shared_embedded_layer_not_independent_witnesses'] and t['no_row_association_or_error_attribution']
expected=[c['id']+'_'+tool for c in reg['cases'] for tool in ['pypdf','pdfplumber']]
assert [r['key'] for r in records]==expected
assert [x['key'] for x in stages if x['stage']=='child_starting']==[x['key'] for x in stages if x['stage']=='child_ended']==expected
signals_by_tool={};retained={}
for index,r in enumerate(records):
    c=reg['cases'][index//2];tool=['pypdf','pdfplumber'][index%2]
    assert r==read(f"results/E777/v1/text/{r['key']}_receipt.json") and r['source']==c['source'] and r['PDF_page']==c['PDF_page'] and r['tool']==tool and r['child_ended']
    assert r['command'][1:3]==['-X','utf8'] and r['command'][-3:]==['--child',c['id'],tool]
    if r['returncode']==0:
        cs=read(f"results/E777/v1/text/{c['id']}_{tool}_child_start.json");assert cs['source']==c['source'] and cs['PDF_page']==c['PDF_page'] and cs['extractions_planned']==1 and cs['parent_pid']==guard['worker_pid'] and cs['tool']==tool
    for stream in ['stdout','stderr']:assert sha(r[stream+'_path'])==r[stream+'_sha256']
    result=[]
    if r['path']:
        path=(R/r['path']).resolve();assert path.is_relative_to(R/'results/E777/v1/text') and path.stat().st_size==r['bytes'] and sha(r['path'])==r['sha256'];retained[r['path']]=sha(r['path'])
    if r['error'] or r['returncode']!=0 or r['timeout'] or r['bytes'] is None:status='EXTRACTOR_FAILURE'
    elif r['bytes']>262144:status='ANALYSIS_CAP_EXCEEDED'
    else:
        try:
            text=(R/r['path']).read_bytes().decode('utf-8');result=reference_signals(text);status='NO_TEXT' if not text.strip() else ('SIGNAL_ONLY_NOT_ROW_PROOF' if result else 'NO_SIGNAL')
        except UnicodeDecodeError:status='UTF8_FAILURE'
    assert status==r['status'] and result==r['signals'];signals_by_tool[r['key']]=dict(status=status,signals=result)
assert not list((R/'results/E777').rglob('*.png')) and t['OCR_added']==t['network_requests']==0
for tag in ['registration','qualification','code_freeze','manual_freeze','text_pipeline']:
    g=read(f'logs/storage_resume_2026_10_03/E777_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
e=dict(utc=datetime.now(timezone.utc).isoformat(),documentary_development=True,unblinded_repeat_image_views=[dict(source=c['source'],PDF_page=c['PDF_page'],views_in_E777=1) for c in reg['cases']],new_distinct_source_pages=0,embedded_text_attempts=4,OCR_added=0,network_requests=0,new_native_images=0,native_DCS_CATMuS_protected_body_reads=0,pristine_evaluation_claimed=False,old_E770_PDF6_unread_unchanged=True,old_source_images_not_changed=True,shared_text_layer_not_independent_witnesses=True)
with (R/'data/metadata/E777_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(e,f,indent=2);f.write('\n')
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_CORRECTNESS_AND_PROVENANCE',P1='MANUAL_LITERAL_STATUS_ONLY',P2='EMBEDDED_TEXT_SIGNAL_ONLY',discrepancy_status='UNRESOLVED_CAUSE_NO_HISTORICAL_ERRATUM',checked_bindings=len(b),source_free_literal_cases=24,manual_repeat_views=2,text_attempts=4,text_results=signals_by_tool,retained_text_hashes=retained,manual_readings={n['id']:n['readings'] for n in m['notes']},scope_closed=True,producer_imports=False,external_peer_review=False,limits='Selected-page code/plan and record/hash/literal controls, not OCR accuracy, independent visual review, geometric row association, historical error or semantic key proof.')
with (R/'results/E777/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
