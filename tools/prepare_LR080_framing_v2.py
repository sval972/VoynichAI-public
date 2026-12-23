from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR080_framing_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/LR080_CONTROL_SOURCE_FRAMING_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
runtime=load('data/metadata/E560_runtime_recovery.json');package=Path(runtime['local_package']);bindings={(package/name).as_posix():h for name,h in runtime['copied_source_hashes'].items()};verify_bindings(bindings)
old=Path('tools/frame_LR080_sources.py').read_text(encoding='utf8');missing=[line for line in old.splitlines() if "bin/'pdftotext.exe'" in line];assert len(missing)==1
replacement="        sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()));from pypdf import PdfReader;reader=PdfReader(path);extracted='\\f'.join(page.extract_text() or '' for page in reader.pages);(out/'paper_extracted_pypdf.txt').write_text(extracted,encoding='utf8');commands.append(['pypdf','6.10.0','PdfReader/page.extract_text','all pages, no normalization'])"
new=Path('tools/frame_LR080_sources_v2.py');assert not new.exists();new.write_text(old.replace("Path('results/LR080/v1/FRAMING')","Path('results/LR080/v1/FRAMING_V2')").replace(missing[0],replacement),encoding='utf8')
paths=['tools/prepare_LR080_framing_v2.py',new.as_posix(),'data/metadata/E560_runtime_recovery.json','results/LR080/v1/FRAMING/paper_pdfinfo.txt','logs/storage_resume_2026_10_03/LR080_CONTROL_SOURCE_FRAMING_guard.json'];bindings.update({x:sha(x) for x in paths});f=Path('data/metadata/LR080_framing_v2_freeze.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings=bindings,original_failure_preserved=True,repair='Missing pdftotext; reuse already-local hash-verified pypdf6.10.0',no_new_download_install_or_scientific_parser=True,source_and_selected_paper_pages_unchanged=True))
