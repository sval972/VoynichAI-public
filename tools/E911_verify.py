from tools import E911_io as io,E911_reference as q
from tools.LR154_verify import process

def work(rp,out):
 reg=io.read(rp);start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['registration_sha256']==io.sha(rp) and end['all_owned_children_ended'] and end['network_OCR_text_extraction_model_native']==0
 last=start['utc'];count=0;ready=False;pages=[];pre=None
 try:expected=q.plan(reg)
 except ValueError:assert end['stop_reason']=='GEOMETRY_NOT_READY';expected=None
 if expected is not None:
  g=io.read(out+'/geometry.json');assert g['ready'] and g['producer']==g['reference']==expected and start['utc']<=g['utc']<=end['utc'];last=g['utc']
  if io.local(out+'/renderer_launch.json').exists():
   command=[io.RENDERER,'-f','25','-l','32','-r','144','-png',str(io.local(reg['source_path'])),str(io.local(out+'/pages/page'))];l,s=process(out+'/renderer',command,start['parent_pid'],90,last,end['utc']);last=s['utc'];count+=1;assert l['compressed_output_cap']==reg['max_compressed_bytes']
   if s['returncode']==0 and not s['timeout'] and not s['output_cap_exceeded'] and io.local(out+'/png_launch.json').exists():
    l,t=process(out+'/png',[io.BUNDLED,'-X','utf8','tools/E911_png_worker.py',rp,out],start['parent_pid'],30,last,end['utc']);count+=1
    if t['returncode']==0 and not t['timeout'] and io.local(out+'/pre_view_audit.json').exists():
     pre=io.read(out+'/pre_view_audit.json');assert l['utc']<=pre['utc']<=t['utc'];pad=len(str(expected['page_count']))
     for row in expected['pages']:pages.append(dict(PDF_page=row['PDF_page'],**q.png(out+'/pages/page-'+str(row['PDF_page']).zfill(pad)+'.png',row['pixels'])))
     assert pre['ready'] and pre['pages']==pages and pre['compressed_bytes']==sum(x['bytes'] for x in pages)<=reg['max_compressed_bytes']
     assert sorted(x.name for x in io.local(out+'/pages').iterdir())==['page-'+str(n).zfill(pad)+'.png' for n in range(25,33)];ready=True
 assert end['children']==count
 if end['seconds']>150:ready=False
 assert end['ready']==ready
 return dict(ready=ready,pages=pages,owned_stages=count,all_owned_children_ended=True)

def observations(rp,out,folder):
 w=work(rp,out);reg=io.read(rp);rows=[];stopped=False;intents=[]
 snapshot=out+'/independent_pre_view_audit.json'if io.synthetic(out)else io.BASE+'/independent_pre_view_audit.json'
 if not w['ready']:return dict(work=w,observations=[],status='PARTIAL_WINDOW',rendered_but_unviewed=reg['fixed_PDF_pages'])
 for row in w['pages']:
  n=row['PDF_page'];prefix=folder+'/'+str(n).zfill(2);ip=prefix+'_view_intent.json';op=prefix+'_observation.json'
  if not io.local(ip).exists():
   assert not io.local(op).exists();stopped=True;continue
  assert not stopped;i=io.read(ip);v=io.read(op);inp=io.read(i['input_path']);assert i['pre_view_snapshot_sha256']==io.sha(snapshot)and i['PDF_page']==n and i['frame_sha256']==row['sha256'] and i['pixels']==row['pixels'] and i['full_frame_original_attempt']is True and i['utc']<=v['recorded_utc'] and v['intent_sha256']==io.sha(ip) and v['input_sha256']==io.sha(i['input_path']) and v['observation']==inp and q.observation(inp,n)
  rows.append(inp);intents.append(n)
  if inp['view_status']!='COMPLETE':stopped=True
 actual=[int(p.name[:2]) for p in io.local(folder).glob('*_view_intent.json')];assert sorted(actual)==intents
 return dict(work=w,observations=rows,status='COMPLETE_WINDOW' if len(rows)==8 and all(x['view_status']=='COMPLETE' for x in rows) else 'PARTIAL_WINDOW',rendered_but_unviewed=[n for n in reg['fixed_PDF_pages'] if n not in intents])
