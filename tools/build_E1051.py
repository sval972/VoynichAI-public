from pathlib import Path
import sys,shutil,os,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1051_io as io
from tools.E1051_contract import resolve,render
from tools.E1051_context_A import validate
def main():
 io.permit();reg=io.read(io.REG);assert not io.local(io.PAPER).exists() and not io.local(io.BASE+'/claims.json').exists();validate(io.context());old=io.read('results/E1044/v1/claims.json');assert len(old)==reg['inherited_claims'];new=[]
 for spec in reg['claims']:
  value=resolve(io.local(spec['source']).read_bytes(),spec['path'],spec['expected']);new.append(dict(**spec,value=value,source_sha256=io.sha(spec['source'])))
 assert len(new)==reg['new_claims'];io.write(io.BASE+'/claims.json',old+new);io.write(io.BASE+'/new_claims.json',new);io.write(io.BASE+'/ledger_bound_before_prose.json',dict(utc=io.now(),claims_SHA256=io.sha(io.BASE+'/claims.json'),inherited=len(old),new=len(new),complete_ledger_written_before_prose=True,pid=os.getpid()))
 paper=io.local(io.PAPER);paper.mkdir(exist_ok=False)
 for source in io.local(io.OLDPAPER).iterdir():
  assert source.is_file()
  if source.name=='claim_table.md':continue
  name={'manuscript.md':'earlier_addendum_v019.md','readiness_audited.md':'earlier_readiness_v019.md'}.get(source.name,source.name);shutil.copyfile(source,paper/name)
 shutil.copyfile(io.local('results/E1044/v1/claims.json'),paper/'inherited_claims_v019.json');text=render(io.local(reg['template']).read_text(encoding='utf8'),new);(paper/'manuscript.md').open('xb').write(text.encode())
 prefix=io.local(io.OLDPAPER+'/claim_table.md').read_bytes();extra='\n\n### v0.20 additions\n\n| Claim | Value | Scope | Frozen source |\n|---|---:|---|---|\n'+''.join('| '+c['id']+' | '+str(c['value'])+' | '+c['description']+' | ['+c['source']+'](../../../'+c['source']+') |\n' for c in new);(paper/'claim_table.md').open('xb').write(prefix+extra.encode())
 io.write(io.BASE+'/build_summary.json',dict(utc=io.now(),status='BUILT_PENDING_INDEPENDENT_AUDIT',pid=os.getpid(),parent_pid=os.getppid(),inherited_claims=len(old),new_claims=len(new),total_claims=len(old+new),new_display_instances=len(re.findall(r'[0-9][0-9,]* \(C[0-9]+\)',text)),new_experiment=False,new_figure=False,no_corpus_raw_source_coordinate_pixel_or_holdout_reads=True,published=False));print('E1051 internal v0.20 built pending independent audit; metadata-only retrospective edition.')
if __name__=='__main__':main()
