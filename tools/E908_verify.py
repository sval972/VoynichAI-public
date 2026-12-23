from tools import E908_io as io,E908_reference as q
from tools.LR154_verify import process

def check(out,pdf,xml):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['PDF_source']==pdf and start['XML_source']==xml and start['PDF_sha256']==io.sha(pdf) and start['XML_sha256']==io.sha(xml)
 assert end['all_owned_children_ended'] and end['network_requests']==end['page_render_text_or_image_extraction']==0
 last=start['utc'];seen=[];records={};technical=False;probe=None;native=None
 def child(name,cmd,worker=False):
  nonlocal last,technical
  stem=out+'/'+name
  if not io.local(stem+'_launch.json').exists():technical=True;return None
  l,s=process(stem,cmd,start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(name)
  for key in ['stdout','stderr']:
   assert s[key+'_raw']['path']==stem+'_'+key+'.bin';raw=io.local(stem+'_'+key+'.bin').read_bytes();assert len(raw)==s[key+'_raw']['bytes']
   try:text=raw.decode('utf8',errors='strict')
   except UnicodeError:assert s[key]is None and not s[key+'_UTF8_valid']
   else:assert text==s[key] and s[key+'_UTF8_valid']
  if s['timeout'] or not s['child_ended'] or worker and s['returncode']!=0:technical=True;return None
  if worker:
   if not io.local(stem+'.json').is_file():technical=True;return None
   r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['source_sha256']==io.sha(pdf if name=='pypdf' else xml) and r['mode']==name
   assert type(r['ready'])is bool and (r['value']is not None)==r['ready'] and (r['diagnostic']is None)==r['ready'];records[name]=r
  return s
 s=child('probe',[io.PDFINFO,'-enc','UTF-8','-box',str(io.local(pdf))])
 if s is not None and s['returncode']==0:
  try:probe=q.probe(s['stdout'])
  except (ValueError,TypeError):pass
 if probe is not None and not technical:
  s=child('all_pdfinfo',[io.PDFINFO,'-enc','UTF-8','-f','1','-l',str(probe),'-box',str(io.local(pdf))])
  if s is not None and s['returncode']==0:
   try:native=q.pdfinfo(s['stdout'],probe)
   except (ValueError,TypeError):pass
  if not technical:child('pypdf',[io.BUNDLED,'-X','utf8','tools/E908_metadata_worker.py','pypdf',pdf,out+'/pypdf.json'],True)
 for mode,exe in [('XML_ET',io.WORKER),('XML_DOM',io.BUNDLED)]:
  if not technical:child(mode,[exe,'-X','utf8','tools/E908_metadata_worker.py',mode,xml,out+'/'+mode+'.json'],True)
 assert end['children']==seen and end['probe_pages']==probe
 technical=technical or end['seconds']>180;assert end['technical_partial']==technical
 pdfagree=False;xmlagree=False;pv=records.get('pypdf',{}).get('value');xv=records.get('XML_ET',{}).get('value');zv=records.get('XML_DOM',{}).get('value')
 if not technical:
  if pv is not None and native is not None:pdfagree=q.agree(pv,native)
  if xv is not None and zv is not None:xmlagree=xv==zv==q.xml_metadata(io.local(xml).read_bytes())
 countagree=pdfagree and xmlagree and pv['page_count']==xv['page_records']
 ready=not technical and pdfagree and xmlagree and countagree
 return dict(P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE' if technical else 'PASS_SCOPED_PROVENANCE',P1='PDF_XML_METADATA_ONLY' if ready else 'PARTIAL_OR_UNSUPPORTED_METADATA',P2='COUNTS_COMPARE_ONLY_ALIGNMENT_UNVERIFIED',P3='NO_TEXT_PIXELS_EDITION_PLANT_MODEL_NATIVE',PDF_metadata_agree=pdfagree,XML_metadata_agree=xmlagree,PDF_XML_counts_agree=countagree,API_imagecount_source_assertion=1096,counts_match_prior_API_assertion=ready and pv['page_count']==1096,PDF= pv,XML=xv,reference_PDF=native,parser_records=records,XML_shared_Expat_limitation=True,leaf_to_PDF_alignment='UNVERIFIED_REQUIRES_FIXED_PHYSICAL_PAGE_CHECK',all_owned_children_ended=True)
