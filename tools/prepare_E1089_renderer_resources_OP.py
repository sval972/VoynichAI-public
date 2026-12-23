"""Project-local unchanged font copies and minimal fontconfig; zero source PDF API."""
from pathlib import Path
from xml.sax.saxutils import escape
import sys,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
from tools.E1010_process_tree_v2 import stop_tree
io.prior.preserved();s=io.read(io.SPEC);source=io.read(s['font_inputs']);fontroot=io.local(s['font_input_root']);fontroot.mkdir(parents=True,exist_ok=False);config=io.local(s['fontconfig_path']);config.parent.mkdir(parents=True,exist_ok=False)
for p in [s['font_cache_root'],'cache/E1089/xdg_cache','cache/E1089/xdg_data']:io.local(p).mkdir(parents=True,exist_ok=False)
selected=[];copies=[]
for row in source['Poppler_selected_executable_and_adjacent_DLLs']:
    p=Path(row['path']);assert p.stat().st_size==row['bytes']and io.digest(p)==row['SHA256'];selected.append(dict(path=p.as_posix(),SHA256=row['SHA256'],role='READ_ONLY_SELECTED_RENDERER_EXE_OR_DLL'))
for row in source['font_input_sources']:
    p=Path(row['source']);raw=p.read_bytes();assert len(raw)==row['bytes']and io.digest(p)==row['SHA256'];out=io.local(row['project_copy']);assert out.parent==fontroot;out.open('xb').write(raw);assert io.sha(row['project_copy'])==row['SHA256'];copies.append(dict(**row,copy_SHA256=io.sha(row['project_copy']),copy_unchanged=True));selected.append(dict(path=out.as_posix(),SHA256=row['SHA256'],role='IGNORED_LOCAL_UNCHANGED_FONT_COPY'))
raw=source['original_fontconfig'];original=Path(raw['path']);assert original.stat().st_size==raw['bytes']and io.digest(original)==raw['SHA256'];snapshot=config.parent/'original_fonts_conf.xml';snapshot.open('xb').write(original.read_bytes())
text='<?xml version="1.0"?>\n<fontconfig>\n <dir>'+escape(fontroot.as_posix())+'</dir>\n <cachedir>'+escape(io.local(s['font_cache_root']).as_posix())+'</cachedir>\n'
for family,target in [('Helvetica','Arial'),('Times','Times New Roman'),('Times-Roman','Times New Roman'),('Courier','Courier New'),('Symbol','Symbol')]:text+=' <alias><family>'+family+'</family><prefer><family>'+target+'</family></prefer></alias>\n'
text+='</fontconfig>\n';config.open('x',encoding='utf8',newline='\n').write(text);selected.append(dict(path=config.as_posix(),SHA256=io.sha(s['fontconfig_path']),role='PROJECT_ONLY_FONTCONFIG_NO_INCLUDES_OR_USER_DIRS'))
root=config.parent;command=[s['Poppler_executable'],'-h'];timeout=False
with(root/'poppler_help_stdout.bin').open('xb')as o,(root/'poppler_help_stderr.bin').open('xb')as e:
    p=subprocess.Popen(command,cwd=R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:code=p.wait(timeout=20)
    except subprocess.TimeoutExpired:timeout=True;stop_tree(p,root/'help_cleanup');code=p.wait(timeout=2)
io.write(io.BASE+'/config/poppler_help_terminal.json',dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None,timeout=timeout,source_PDF_argument_present=False));assert code==0 and not timeout
io.write('data/metadata/E1089_renderer_resource_preparation.json',dict(utc=io.now(),selected_static_inputs=selected,font_copies=copies,fontconfig=dict(path=s['fontconfig_path'],SHA256=io.sha(s['fontconfig_path']),font_directory=s['font_input_root'],cache_directory=s['font_cache_root'],no_includes_or_user_font_dirs=True),original_config_snapshot=dict(path=snapshot.relative_to(R).as_posix(),SHA256=io.sha(snapshot.relative_to(R).as_posix())),mutable_project_cache_not_runtime_byte_pinned=True,local_font_copies_not_committed_or_remote_clone_available=True,all_OS_or_import_attestation=False,source_document_APIs=0))
io.storage();print('E1089 unchanged13fontcopies/minimalprojectfontconfig/rendererfootprint prepared; source PDF unopened, no render or pixels.')
