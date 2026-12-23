from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E721_'+n+'.json')['bindings'])
p=load('data/metadata/E721_preregistration.json');out=Path('results/E721/v1');selection=load(out/'source_selection.json');cue=load(out/'primed_source_cues.json');r=load(out/'acquisition_receipt.json')
candidate=load('results/E719/v1/candidates.json')[0];assert p['candidate']==candidate==selection['candidate']
split=load('data/metadata/folio_split.json');assert split[candidate['folio_group']]['split']=='train' and candidate['page'] in split[candidate['folio_group']]['pages']
inventory=load('data/metadata/yale_canvases.json');matches=[c for c in inventory['canvases'] if c['label']=={'none':[candidate['page'][1:]]}];assert len(matches)==1
c=matches[0];assert len(c['images'])==1 and c['index']==160 and c['canvas_id']==selection['canvas_id'] and selection['canvas_index']==160
im=c['images'][0];assert im==selection['image_metadata'] and im['id']==selection['image_uri']==r['requested_url']
assert [im['width'],im['height']]==[c['width'],c['height']]==selection['expected_dimensions']==[2714,3735]
raw=load('data/raw/metadata/yale_2002046_manifest.json');canvas=raw['items'][160];assert canvas['id']==c['canvas_id'] and canvas['label']==c['label']
assert canvas['items'][0]['items'][0]['body']==im
with gzip.open('results/E719/v1/TRAIN_source_rows.jsonl.gz','rt',encoding='utf8') as f:rows=[json.loads(line) for line in f]
for s,ix in candidate['source_indices'].items():
    target=rows[ix];assert target==cue['candidate_source_rows'][s] and target['locus_id']==candidate['locus_id']
    selected=[x for x in rows if x['source_id']==s and x['page']==candidate['page'] and x['locus_type'].startswith('L')]
    selected.sort(key=lambda x:x['source_line_start']);assert cue['source_order_cues'][s]==dict(all_nominal_labels=15,target_ordinal_one_based=8,not_physical_reading_order=True)
    assert selected[7]['locus_id']==candidate['locus_id']
assert cue['fixtures']==8 and cue['new_observer_not_blind_or_independent'] and cue['transcription_word_meaning'] is None
assert p['get_cap']==r['get_attempts']==1 and p['view_cap']==1 and r['views']==0 and not r['image_admitted'] and not r['redirects_allowed']
assert 'status' not in r and 'stream' not in r and 'body_sha256' not in r and 'body_bytes' not in r
assert not Path(r['raw_path']).exists() and not (out/'source_verified.jpg').exists()
graph=load('data/raw/native_images/E721/outer_exception_graph.json');assert graph['nodes'][0]['type']=='URLError'
assert graph['nodes'][1]['type']=='PermissionError' and all(n['partial_hex'] is None for n in graph['nodes'])
assert len(r['errors'])==1 and 'WinError 10013' in r['errors'][0]
assert datetime.fromisoformat(p['utc'])<datetime.fromisoformat(cue['utc'])<datetime.fromisoformat(r['utc'])
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=8,exact_first_candidate='f88r.13',page='f88r',TRAIN_group='f88',canvas_index=160,expected_dimensions=[2714,3735],request_attempts=1,HTTP_response_received=False,body_created=False,local_socket_permission_failure=True,views=0,image_admitted=False,P1='NOT_RUN',P2='NOT_RUN',P3='NOT_RUN',no_physical_disk_failure=True,scope_closed=True,limits='Selection/source-cue preservation checked, not network availability or visual/semantic truth. No image inspection occurred.'))
print(load(out/'independent_audit.json'))
