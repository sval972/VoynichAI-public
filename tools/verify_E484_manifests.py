from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E484_preregistration.json');f=load('data/metadata/E484_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings'])
receipts=load('results/E484/v1/receipts.json');records=load('results/E484/v1/selections.json');checked=0
for i,(r,record) in enumerate(zip(receipts,records)):
 assert r['url']==p['selected'][i]['manifest_url'] and r['label']==p['selected'][i]['selected_first_text_leaf_label']
 if r['status']!='pass_source':
  assert record['selection'] is None
  continue
 path=Path(r['raw_path']);assert sha(path)==r['sha256'] and path.stat().st_size==r['received_bytes'] and r['HTTP_status']==200
 m=json.loads(path.read_bytes())
 if m.get('@type')=='sc:Manifest':
  assert len(m['sequences'])==1;canvases=m['sequences'][0]['canvases'];chosen=[(j,c) for j,c in enumerate(canvases) if c.get('label')==r['label']]
  if record['selection'] is not None:
   assert len(chosen)==1;j,c=chosen[0];assert len(c['images'])==1;body=c['images'][0]['resource'];s=record['selection']
   assert s['version']==2 and s['canvas_count']==len(canvases) and s['canvas_ordinal']==j and s['canvas_id']==c['@id'] and s['image_url']==body['@id']
   assert s['canvas_dimensions']==[c['width'],c['height']] and s['image_dimensions']==[body['width'],body['height']] and s['format']==body.get('format') and s['service']==body.get('service')
   assert s['license']==m.get('license') and s['attribution']==m.get('attribution');checked+=1
 else:raise ValueError('Independent v3 audit required before accepting real v3 source')
dump(Path('results/E484/v1/independent_manifest_audit.json'),dict(status='pass',cases=len(records),ready_checked=checked,exact_raw_sources=True,independent_direct_traversal=True,shared_JSON_library=True))
