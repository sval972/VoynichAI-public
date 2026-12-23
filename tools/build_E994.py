from pathlib import Path
import sys,shutil,hashlib,re,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E994_io as io
from tools.E994_document_contract import resolve,render
io.permit();reg=io.read(io.REG);assert not io.local(io.PAPER).exists()and not io.local(io.BASE+'/claims.json').exists();old=io.read('results/E750/v1/claims.json');assert len(old)==1279;new=[]
for spec in reg['claims']:
 value=resolve(io.local(spec['source']).read_bytes(),spec['path'],spec['expected']);new.append(dict(**spec,value=value,source_sha256=io.sha(spec['source'])))
assert len(new)==34;io.local(io.BASE).mkdir(parents=True,exist_ok=True);io.write(io.BASE+'/claims.json',old+new);io.write(io.BASE+'/new_claims.json',new);io.write(io.BASE+'/ledger_bound_before_prose.json',dict(utc=io.now(),claims_SHA256=io.sha(io.BASE+'/claims.json'),inherited=1279,new=34,complete_ledger_written_before_prose=True,pid=os.getpid()))
paper=io.local(io.PAPER);paper.mkdir(exist_ok=False)
for source in io.local(io.OLDPAPER).iterdir():
 if source.is_file()and source.name not in ['manuscript.md','claim_table.md','readiness_audited.md']:shutil.copyfile(source,paper/source.name)
shutil.copyfile(io.local(io.OLDPAPER+'/manuscript.md'),paper/'earlier_addendum_v016.md');shutil.copyfile(io.local('results/E750/v1/claims.json'),paper/'inherited_claims_v016.json')
text=render(io.local('papers/templates/E994_v017_template.md').read_text(encoding='utf8'),new);(paper/'manuscript.md').open('xb').write(text.encode())
prefix=io.local(io.OLDPAPER+'/claim_table.md').read_bytes();extra='\n\n### v0.17 additions\n\n| Claim | Value | Scope | Frozen source |\n|---|---:|---|---|\n'+''.join('| '+c['id']+' | '+str(c['value'])+' | '+c['description']+' | ['+c['source']+'](../../../'+c['source']+') |\n'for c in new);(paper/'claim_table.md').open('xb').write(prefix+extra.encode())
io.write(io.BASE+'/build_summary.json',dict(utc=io.now(),status='BUILT_PENDING_INDEPENDENT_AUDIT',pid=os.getpid(),parent_pid=os.getppid(),inherited_claims=1279,new_claims=34,total_claims=1313,new_display_instances=len(re.findall(r'[0-9][0-9,]* \(C[0-9]+\)',text)),new_experiment=False,new_figure=False,new_corpus_or_coordinate_reads=False,published=False))
print('E994 internal v0.17built pending separate audit; no corpus/coordinate/source payload read or new experiment.')
