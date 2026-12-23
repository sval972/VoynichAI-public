from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,shutil,re,time,os
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
start=time.perf_counter();p=load('data/metadata/LR102_preregistration.json')
for n in ('preregistration','code_freeze','source_freeze'):verify_bindings(load('data/metadata/LR102_'+n+'.json')['bindings'])
temp=Path('cache/LR102/temp');temp.mkdir(parents=True,exist_ok=True);os.environ['TEMP']=os.environ['TMP']=str(temp.resolve())
pdf=load('results/LR102/v1/acquisition_receipt.json')['PDF_path'];out=Path('data/processed/LR102_paper_text');assert not out.exists();out.mkdir(parents=True)
binaries={name:shutil.which(name) for name in ('pdfinfo','pdftotext','pdftoppm')};assert all(binaries.values())
runtime={name:dict(path=path,sha256=sha(Path(path))) for name,path in binaries.items()}
info=subprocess.run([binaries['pdfinfo'],'-enc','UTF-8',pdf],capture_output=True,check=False,timeout=120)
(out/'pdfinfo.stdout.bin').write_bytes(info.stdout);(out/'pdfinfo.stderr.bin').write_bytes(info.stderr);assert info.returncode==0
metadata=info.stdout.decode('utf8');match=re.search(r'(?m)^Pages:\s+(\d+)',metadata);assert match;pages=int(match[1]);assert pages==p['expected_pages']==41
full=out/'full_layout.txt';command=[binaries['pdftotext'],'-layout','-enc','UTF-8',pdf,str(full)];result=subprocess.run(command,capture_output=True,timeout=120)
(out/'pdftotext.stdout.bin').write_bytes(result.stdout);(out/'pdftotext.stderr.bin').write_bytes(result.stderr);assert result.returncode==0
content=full.read_bytes().decode('utf8');parts=content.split('\f');assert len(parts)==pages+1 and not parts[-1].strip()
(out/'terminal_formfeed_tail.txt').write_bytes(parts[-1].encode('utf8'));records=[]
for i,page in enumerate(parts[:-1],1):
    path=out/f'page_{i:03d}.txt';path.write_bytes(page.encode('utf8'));lines=page.splitlines()
    records.append(dict(PDF_page_one_based=i,path=path.as_posix(),sha256=sha(path),lines=len(lines),nonempty_lines=sum(bool(s.strip()) for s in lines)))
dump(Path('results/LR102/v1/extraction_receipt.json'),dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,source_PDF=pdf,source_PDF_sha256=sha(pdf),PDF_pages=pages,pdfinfo_metadata=metadata,full_layout_path=full.as_posix(),full_layout_sha256=sha(full),formfeed_parts=len(parts),pages=records,runtime_binaries=runtime,article_read_claim=False,visual_views=0,extraction_not_layout_certification=True,seconds=time.perf_counter()-start))
print(dict(pages=pages,metadata=metadata,seconds=time.perf_counter()-start))
