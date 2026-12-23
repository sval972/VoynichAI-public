from tools import E847_io as io
from tools.E847_reference_v2 import pdfinfo,agrees
def work(rp,out):
 reg=io.read(rp);start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['registration_sha256']==io.sha(rp) and start['parent_pid']==end['parent_pid'] and end['all_owned_children_ended'];last=start['utc'];seen=0
 commands=[('geometry',[io.BUNDLED,'-X','utf8','tools/E847_geometry_worker.py',rp,out+'/producer_geometry.json'],60),('pdfinfo',[io.PDFINFO,'-f','9','-l','14','-box',str(io.local(reg['source_path']))],60),('renderer',[io.RENDERER,'-f','9','-l','14','-r','144','-png',str(io.local(reg['source_path'])),str(io.local(out+'/pages/page'))],120),('png',[io.BUNDLED,'-X','utf8','tools/E847_png_worker.py',out+'/geometry_audit.json',out+'/pages',out+'/pre_view_audit.json'],60)]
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
 assert seen==4 and not end['deadline_exceeded'] and end['seconds']<=240 and end['stop_reason']=='READY_FOR_FIXED_VIEWS'
 g=io.read(out+'/geometry_audit.json');assert g['ready'] and g['producer']==io.read(out+'/producer_geometry.json') and g['reference']==pdfinfo(io.read(out+'/pdfinfo_supervisor.json')['stdout'],reg['fixed_PDF_pages']) and agrees(g['producer'],g['reference'])
 p=io.read(out+'/pre_view_audit.json');assert p['ready'] and [x['PDF_page'] for x in p['pages']]==list(range(9,15)) and p['compressed_bytes']==sum(x['bytes'] for x in p['pages'])<=reg['max_compressed_output_bytes']
 for row,geo in zip(p['pages'],g['producer']['pages']):assert row['pixels']==geo['pixels'] and row['sha256']==io.sha(row['path']) and io.local(row['path']).stat().st_size==row['bytes']
 return dict(ready=True,pages=p['pages'],owned_stages=seen)
