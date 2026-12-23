from tools import E846_io as io
from tools.E846_reference import pdfinfo
def work(rp,out):
 reg=io.read(rp);start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['registration_sha256']==io.sha(rp) and start['parent_pid']==end['parent_pid'] and end['all_owned_children_ended'];last=start['utc'];seen=0
 commands=[('geometry',[io.BUNDLED,'-X','utf8','tools/E846_geometry_worker.py',rp,out+'/producer_geometry.json'],60),('pdfinfo',[io.PDFINFO,'-f','31','-l','32','-box',str(io.local(reg['source_path']))],60),('renderer',[io.RENDERER,'-f','31','-l','32','-r','144','-png',str(io.local(reg['source_path'])),str(io.local(out+'/pages/page'))],90),('png',[io.BUNDLED,'-X','utf8','tools/E846_png_worker.py',out+'/geometry_audit.json',out+'/pages',out+'/pre_view_audit.json'],60)]
 for label,command,cap in commands:
  stem=out+'/'+label
  if not io.local(stem+'_launch.json').exists():break
  l=io.read(stem+'_launch.json');s=io.read(stem+'_supervisor.json');seen+=1
  assert l['command']==s['command']==command and l['child_pid']==s['child_pid'] and l['parent_pid']==s['parent_pid']==start['parent_pid'] and 0<l['timeout_seconds']<=cap and last<=l['utc']<=s['utc']<=end['utc'] and s['child_ended'];last=s['utc']
  for name in ['stdout','stderr']:
   assert io.sha(s[name+'_raw']['path'])==s[name+'_raw']['sha256']
   if s[name+'_UTF8_valid']:assert io.local(s[name+'_raw']['path']).read_bytes().decode('utf8')==s[name]
  if s['returncode']!=0 or s['timeout'] or s.get('output_cap_exceeded'):break
 assert seen==end['owned_children_started']
 if not end['ready']:return dict(ready=False,pages=[],owned_stages=seen)
 assert seen==4 and not end['deadline_exceeded'] and end['seconds']<=180 and end['stop_reason']=='READY_FOR_FIXED_VIEWS'
 g=io.read(out+'/geometry_audit.json');assert g['ready'] and g['producer']==io.read(out+'/producer_geometry.json')==g['reference']==pdfinfo(io.read(out+'/pdfinfo_supervisor.json')['stdout'],reg['fixed_PDF_pages'])
 p=io.read(out+'/pre_view_audit.json');assert p['ready'] and [x['PDF_page'] for x in p['pages']]==[31,32] and p['compressed_bytes']==sum(x['bytes'] for x in p['pages'])<=reg['max_compressed_output_bytes']
 for row,geo in zip(p['pages'],g['producer']['pages']):assert row['pixels']==geo['pixels'] and row['sha256']==io.sha(row['path']) and io.local(row['path']).stat().st_size==row['bytes']
 return dict(ready=True,pages=p['pages'],owned_stages=seen)

def decision(obs,records,reg):
 assert set(records)==set(reg['record_keys']);by_page={x['PDF_page']:x for x in obs};admitted={};complete=[p for p in reg['fixed_PDF_pages'] if p in by_page and by_page[p]['view_status']=='COMPLETE']
 for key in reg['record_keys']:
  item=records[key]
  if item is None:admitted[key]=None;continue
  assert set(item)=={'PDF_page','literal_index','text','basis','full_requirement_attested'} and type(item['PDF_page'])is int and item['PDF_page'] in complete and type(item['literal_index'])is int and item['full_requirement_attested'] is True and item['basis'] in reg['allowed_bases']
  literal=by_page[item['PDF_page']]['visible_literals'][item['literal_index']];assert literal['text']==item['text'] and literal['role']==key and literal['confidence']=='HIGH' and literal['basis']==item['basis'];admitted[key]=item
 return dict(P1='COMPLETE_GENERATOR_RECORDS_FOR_SEPARATE_SPECIFICATION_REVIEW' if all(admitted.values()) else 'METHOD_RECORDS_PARTIAL_OR_UNKNOWN',P2='COMPLETE_WINDOW_READING' if complete==reg['fixed_PDF_pages'] else 'PARTIAL',P3='READINESS_REVIEW_ONLY_NO_SIMULATION',records=admitted,all_required_inputs_resolved=all(admitted.values()),single_semantic_observer_not_external_truth=True,original_E839_E841_gates_unchanged=True)
