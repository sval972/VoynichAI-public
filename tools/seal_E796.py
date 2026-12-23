from pathlib import Path
from datetime import datetime,timezone
import json,sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E796/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX' and a['checked_bindings']==46 and a['page_count']==208 and a['node_count']==3 and a['empty_object_node_labels']==1
index=read('results/E796/v1/run/00_analysis.json');plan=read('results/E796/v1/index_reading/plan.json');assert plan['ready'] and plan['characters']==48985 and len(plan['chunks'])==7 and plan['source_index_sha256']==sha(plan['source_index_path'])
parts=[]
for i,c in enumerate(plan['chunks']):
    assert i==c['index'] and c['start_character']==i*8000 and c['end_character']==i*8000+c['characters']
    raw=(R/c['path']).read_bytes();assert sha(c['path'])==c['sha256'] and len(raw.decode())==c['characters']
    receipt=read(f'results/E796/v1/index_reading/view_{i:03d}.json');assert receipt['chunk']==c and receipt['emitted_to_guard_log_for_same_agent_reading']
    log=f'logs/storage_resume_2026_10_03/E796_index_view_{i:02d}_v1.log';assert (R/log).read_text(encoding='utf8')==raw.decode()+'\n'
    g=read(log.replace('.log','_guard.json'));assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    assert datetime.fromisoformat(receipt['utc'])>datetime.fromisoformat(read('results/E796/v1/independent_audit.json')['utc'])
    parts.append(raw.decode())
text=''.join(parts);assert len(text)==48985 and hashlib.sha256(text.encode()).hexdigest()==plan['index_payload_sha256']
assert json.loads(text)==[dict(kind='page',**p) for p in index['pages']]+[dict(kind='node',**n) for n in index['nodes']]
assert len(list((R/'results/E796/v1/index_reading').glob('view_*.json')))==7
for tag in ['independent_audit_v1','index_prepare_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E796_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
p=index['pages'][205];assert p['pagetitle']=='XVII. Aristotelis Ars Notaria' and p['pageptr']=='607272' and p['pagefile']=='607273.url' and p['source_JSON_pointer']=='/node/node/1/page/15'
assert sum(p['pagefile'].endswith('.jp2') for p in index['pages'])==190 and sum(p['pagefile'].endswith('.url') for p in index['pages'])==18
observation=dict(utc=datetime.now(timezone.utc).isoformat(),metadata_index_read_once_after_terminal_audit=True,complete_chunks=7,characters=48985,records=211,JP2_labelled_entries=190,URL_labelled_entries=18,target_label_lead=p,target_range_established=False,original_images_unread=True,old_to_modern_mapping='UNVERIFIED',Aristotle_authorship='UNESTABLISHED',same_agent_not_external_human=True)
with (R/'results/E796/v1/manual_index_observations.json').open('x',encoding='utf8') as f:json.dump(observation,f,indent=2);f.write('\n')
x=dict(network_requests=0,source_role='Post-response informed metadata DEVELOPMENT',source_bytes=15377,raw_source_unchanged=True,metadata_index_records_read=211,index_chunks_read=7,index_characters_read=48985,page_entries=208,node_entries=3,empty_object_labels_preserved=1,original_page_or_image_reads=0,body_OCR_vocabulary_native_or_protected=False,old_E794_failure_unchanged=True,old_E793_component_query_closed=True,witness_identity=False,complete_rules=False,manual_reading_observer='Same agent, no external peer review')
with (R/'data/metadata/E796_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/E796_{name}.json')['bindings'])
note='E796 CLOSED:local retained-source tree fits declared empty-object nodetitle allowance;208page/3node entries/1rawemptyobject retained.46-binding independent audit PASS/40tree controls/reader-v2 correction before freeze. Complete metadata index read once after terminal audit:7chunks/48985chars/211records;190JP2 labels+18URL contents. Entry205 /node/node/1/page/15 titleXVII.Aristotelis Ars Notaria pageptr STRING607272/file607273.url is literal metadata LEAD only, not range/image/witness. ZeroGET/originalpages/images/native/protected body. E794 NOT_READY/E793 CLOSED preserved. Next separately register literal entry metadata/access readiness.'
print(seal('E796','reports/E796_EMPTY_NODE_LABEL_STRUCTURE_INDEX_REPORT.md',note,[],'New declared metadata schema plus complete bounded index reading; no original text/image admission',b))
