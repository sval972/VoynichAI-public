from pathlib import Path
R=Path(__file__).resolve().parents[1]
names=['E801_contract.py','E801_reference.py','E801_geometry.py','E801_render_process.py','audit_E801.py','run_E801_geometry.py','run_E801_geometry_audit.py','run_E801_pre_view.py','run_E801_final.py','prepare_E801_next_view.py','freeze_E801.py','qualify_E801.py']
for old in names:
 s=(R/'tools'/old).read_text().replace('E801','E806')
 if old in ['E801_contract.py','E801_reference.py','E801_geometry.py','audit_E801.py','prepare_E801_next_view.py']:
  s=s.replace('list(range(1,9))','[1,2,3,4,5,6,7,8,46,47,48,49]').replace('[1,2,3,4,5,6,7,8]','[1,2,3,4,5,6,7,8,46,47,48,49]').replace('201326592','402653184').replace('192*1024*1024','384*1024*1024').replace('100663296','167772160').replace('len(r.pages)<8','len(r.pages)!=49').replace('len(reader.pages)<8','len(reader.pages)!=49').replace('for i in range(8):','for i in [0,1,2,3,4,5,6,7,45,46,47,48]:').replace('len(inv)!=8 or len(files)!=8','len(inv)!=12 or len(files)!=12').replace('ALL_EIGHT_OBSERVATIONS_COMPLETE','ALL_TWELVE_OBSERVATIONS_COMPLETE')
 if old.startswith('run_E801_'):s=s.replace("'/parser',60)","'/parser',30)").replace("'/geometry_audit_child',60)","'/geometry_audit_child',30)").replace("'/pre_view_child',120)","'/pre_view_child',30)")
 if old=='E801_render_process.py':
  s=s.replace('cap=100663296','cap=167772160').replace('start=time.monotonic();p=subprocess.Popen','launch_utc=io.now();start=time.monotonic();p=subprocess.Popen').replace('dict(utc=io.now(),child_pid=p.pid,parent_pid=os.getpid(),command=command,timeout_seconds=timeout','dict(utc=launch_utc,child_pid=p.pid,parent_pid=os.getpid(),command=command,timeout_seconds=timeout')
 with (R/'tools'/old.replace('E801','E806')).open('x',encoding='utf8') as f:f.write(s)
s=(R/'tools/E805_io.py').read_text().replace('E805','E806').replace("BASE='results/E806/v1/admission';RAW='data/raw/external_methods/E806'","BASE='results/E806/v1';SOURCE='data/raw/external_methods/E805/01_entity.bin'\nRENDERER=str(Path(PDFINFO).with_name('pdftoppm.exe'))")
with (R/'tools/E806_io.py').open('x',encoding='utf8') as f:f.write(s)
