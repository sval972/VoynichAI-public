from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
m=load('results/E212/report_artifact_manifest.json')
for p,h in m['hashes'].items():assert sha(p)==h
p=Path('reports/E212_KNOWN_KEY_CONTEXT_RECOVERY_REPORT.md');t=p.read_text(encoding='utf-8');out=Path('reports/E212_KNOWN_KEY_CONTEXT_RECOVERY_REPORT_v2.md');assert not out.exists()
old='and their94-total matched character-shuffled controls';new='and47 matched character-shuffled controls (94 messages total)';assert t.count(old)==1;t=t.replace(old,new)
old='approximately33–49%';assert t.count(old)==1;t=t.replace(old,'approximately32–49%')
t=t.replace('2026-10-04. Complete independently checked experiment.','2026-10-04. Editorial edition v2: clarifies control-message count and rounds the preserved-space error range correctly; original report and all results remain unchanged. Complete independently checked experiment.',1);out.write_text(t,encoding='utf-8')
facts=load('results/E212/v2/strata.json');rates=[100*z['CER'] for z in facts if z['rate']=='0' and z['kind']=='natural' and z['arm']=='MATCHING_BIGRAM'];assert min(rates)>32 and min(rates)<33 and max(rates)<49
manifest=Path('results/E212/editorial_edition_v2.json');dump(manifest,dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),original_sha256=sha(p),edition_sha256=sha(out),writer_sha256=sha(__file__),changes=['47 natural +47 shuffled =94 total','preserved-space rounded range32–49%'],preserved_space_exact_percent_range=[min(rates),max(rates)],original_manifest_unchanged=True,no_science_outcome_change=True))
for name in ('README.md','EXPERIMENTS.md'):
 z=Path(name);z.write_text(z.read_text(encoding='utf-8')+'\nE212 [editorial edition v2](reports/E212_KNOWN_KEY_CONTEXT_RECOVERY_REPORT_v2.md) clarifies47+47 messages and32–49% preserved-space range; original sealed report/results unchanged.\n',encoding='utf-8')
paths=[out.as_posix(),manifest.as_posix(),'tools/create_E212_editorial_edition_v2.py','README.md','EXPERIMENTS.md'];f=Path('logs/E212_editorial_v2_pathspec.bin');assert not f.exists();f.write_bytes(b''.join((':(literal)'+x).encode()+b'\0' for x in paths));base=['git','-c','safe.directory='+Path.cwd().as_posix()];subprocess.run(base+['add','-f','--pathspec-from-file='+f.as_posix(),'--pathspec-file-nul'],check=True);subprocess.run(base+['commit','-q','-m','Add preserved-source editorial edition clarifying context report counts'],check=True);print(dict(status='pass',range_percent=[min(rates),max(rates)]))