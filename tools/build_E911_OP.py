from pathlib import Path
import sys,ast,re,tokenize,io as stream
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E911_preregistration.json').exists()
f=read('data/metadata/E910_code_freeze.json');rows=[]
names=['E910_io.py','E910_contract.py','E910_reference.py','E910_png_worker.py','E910_verify.py',
 'E910_reading.py','run_E910.py','record_E910_observation.py','issue_E910_launch_permit.py',
 'E910_gate.py','E910_view_intent.py','prepare_E910_views.py','final_E910.py','E910_pairs.py',
 'E910_pair_reference.py','qualify_E910_frames.py','qualify_E910_links.py','qualify_E910_bounds.py']
for name in names:
 old='tools/'+name;assert sha(old)==f['bindings'][old],old
 s=local(old).read_text(encoding='utf8').replace('E910','E911')
 if name=='qualify_E910_links.py':
  toks=[]
  for tok in tokenize.generate_tokens(stream.StringIO(s).readline):
   if tok.type==tokenize.NUMBER and tok.string in {'9','10','8','16','24','25'}:
    tok=tok._replace(string={'9':'25','10':'26','8':'24','16':'8','24':'32','25':'33'}[tok.string])
   toks.append(tok)
  s=tokenize.untokenize(toks)
 else:
  for a,b in [('range(9,25)','range(25,33)'),('range(9,n)','range(25,n)'),('range(n,25)','range(n,33)'),
   ('n-9','n-25'),('n<9 or n>24','n<25 or n>32'),("'-f','9','-l','24'","'-f','25','-l','32'"),
   ('len(rows)==16','len(rows)==8'),('len(q[\'actual_stage_cases\'])','len(q[\'actual_stage_cases\'])')]:s=s.replace(a,b)
 if name=='qualify_E910_frames.py':
  for a,b in [('==16','==8'),('PDF_page=9','PDF_page=25'),('o,9','o,25'),('page-09','page-25'),
   ('original_page09','original_page25'),('/09_', '/25_'),("v['PDF_page']=10","v['PDF_page']=26"),
   ('16frame','8frame'),('selected16','selected8'),('fixture_frames=16','fixture_frames=8')]:s=s.replace(a,b)
  s=s.replace("assert not io.local(Q+'/owned32.pdf').exists()","assert io.local('results/E910/v1/qualification/owned32.pdf').exists()")
  s=s.replace("Q+'/owned32.pdf'","'results/E910/v1/qualification/owned32.pdf'")
  s=s.replace("'botanical_specimen_visible':'YES'","'botanical_specimen_visible':'YES'")
  s=s.replace('documented_locators=[])','documented_locators=[],plate_number_claims=[])')
 if name=='qualify_E910_bounds.py':
  # Eight frames require a larger per-frame fixture to breach aggregate40MiB.
  s=s.replace("'aggregate-cap',900,1000","'aggregate-cap',1400,1400")
 if name in ['E910_pairs.py','E910_pair_reference.py']:
  s=s.replace('def extension(v):','def base_extension(v):').replace('def inventory(rows):','def pair_inventory(rows):')
 target='tools/'+name.replace('E910','E911');ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=old,source_SHA256=sha(old),target=target,initial_SHA256=sha(target)))
write('data/metadata/E911_derivation.json',dict(utc=now(),origin_freeze_SHA256=sha('data/metadata/E910_code_freeze.json'),
 files=rows,changed_schedule=[25,32],new_target_extensions_and_tests_to_be_frozen_before_source=True,
 old_code_results_sources_views_unchanged=True,no_actual_source_render_view=True))
print('E911 adapters instantiated; target extensions still required before tests/freeze.')
