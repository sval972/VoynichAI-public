from pathlib import Path
import sys,json,re,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1051_io as io
from tools.E1000_frame_B import decode
from tools.E1051_context_B import validate
def main():
 io.permit();g=io.guard('OP_E1051_build_v1');reg=io.read(io.REG);validate(io.context());paper=io.local(io.PAPER);oldpaper=io.local(io.OLDPAPER);old=decode(io.local('results/E1044/v1/claims.json').read_bytes());claims=decode(io.local(io.BASE+'/claims.json').read_bytes());new=decode(io.local(io.BASE+'/new_claims.json').read_bytes());n=len(old)
 assert n==reg['inherited_claims'] and len(new)==reg['new_claims'] and claims[:n]==old and claims[n:]==new and len(claims)==n+len(new)
 assert [c['id'] for c in new]==['C'+str(n+1+i) for i in range(len(new))] and len({c['id'] for c in claims})==len(claims)
 for c,spec in zip(new,reg['claims']):
  assert {k:c[k] for k in spec}==spec and c['source_sha256']==io.sha(spec['source']);value=decode(io.local(spec['source']).read_bytes())
  for part in spec['path']:
   if type(value)is dict:assert type(part)is str and part in value
   else:assert type(value)is list and type(part)is int and 0<=part<len(value)
   value=value[part]
  assert type(value)is int and value==spec['expected']==c['value']
 preserved=0
 for p in oldpaper.iterdir():
  assert p.is_file()
  if p.name=='claim_table.md':assert (paper/'claim_table.md').read_bytes().startswith(p.read_bytes());continue
  name={'manuscript.md':'earlier_addendum_v019.md','readiness_audited.md':'earlier_readiness_v019.md'}.get(p.name,p.name);assert p.read_bytes()==(paper/name).read_bytes();preserved+=1
 assert (paper/'inherited_claims_v019.json').read_bytes()==io.local('results/E1044/v1/claims.json').read_bytes()
 text=(paper/'manuscript.md').read_text(encoding='utf8');matches=re.findall(r'([0-9][0-9,]*) \((C[0-9]+)\)',text);bylabel={c['label']:c for c in new};byid={c['id']:c for c in new};assert {cid for _,cid in matches}==set(byid)
 for number,cid in matches:assert number==format(byid[cid]['value'],',')
 # Independent segmented template reconstruction, without producer resolver/renderer.
 segments=re.split(r'(\{\{[A-Z0-9_]+\}\})',io.local(reg['template']).read_text(encoding='utf8'));rebuilt=[]
 for segment in segments:
  if segment.startswith('{{') and segment.endswith('}}'):
   c=bylabel[segment[2:-2]];rebuilt.append(format(c['value'],',')+' ('+c['id']+')')
  else:rebuilt.append(segment)
 assert ''.join(rebuilt)==text and '{{' not in text and '}}' not in text
 scrub=re.sub(r'[0-9][0-9,]* \(C[0-9]+\)','',text);scrub=re.sub(r'\b(?:E|C)[0-9]+\b|v[0-9]+\.[0-9]+|22October2026','',scrub);assert re.search(r'(?<![\w.])[0-9]+(?![\w.])',scrub) is None
 required=['**Question.**', '**Approach.**', '**Findings.**', '**Limitations.**', '**Next step.**', 'fixed classifier failed and is retired', 'Oracle fit is not achieved predictive accuracy', 'Its documentary assertions remain None, not False', 'before UTF8 decoding', 'do not certify equal segmentation or authenticated physical pen contacts', 'adaptive descriptive squared deviations, not causal contributions', 'Serialization is not authenticated acquisition chronology', 'No fatigue or physical order cause is established', 'not external researchers', 'not independent new confirmation', 'No paper has been submitted or published', 'The analytical note was not committed before the actual run', 'without backdating', 'Main native validation/test text stays closed', 'No native source, model, feature, anchor or corpus was admitted', 'not a fresh full historical payload byte audit', 'additional TRUNCATED exposure', 'exact additional original return not retained/recorded', 'Original UJIpenchars and Version2 remain separate witnesses', 'Statistical prediction with justified priors is not excluded', 'Close the modern group-count diagnostic sequence']
 normalized=' '.join(text.lower().split())
 for phrase in required:assert ' '.join(phrase.lower().split()) in normalized,phrase
 links=0
 for md in paper.glob('*.md'):
  for target in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
   if target.startswith(('http:','https:','mailto:','#')):continue
   path=(md.parent/target.split('#')[0]).resolve();assert path.is_relative_to(R) and path.is_file(),str(path);links+=1
 summary=io.read(io.BASE+'/build_summary.json');assert summary['pid']==g['worker_pid'] and g['script']=='tools/build_E1051.py' and summary['total_claims']==len(claims) and summary['new_display_instances']==len(matches) and summary['new_experiment'] is False and summary['new_figure'] is False and summary['no_corpus_raw_source_coordinate_pixel_or_holdout_reads'] is True
 io.local(io.PAPER+'/readiness_audited.md').open('xb').write(b'Internal v0.20 selected metadata/context/preservation/local-link audit passes. Prior edition unchanged. No new empirical experiment, raw source, corpus, coordinate, pixel or holdout read. Unsubmitted/unpublished; novelty, rights, human responsibility and external review unresolved. No native decipherment.\n')
 paths={p.relative_to(R).as_posix() for p in paper.iterdir() if p.is_file()}|{io.BASE+'/'+name for name in ['claims.json','new_claims.json','ledger_bound_before_prose.json','build_summary.json']};bindings={p:io.sha(p) for p in sorted(paths)};bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',P1='PASS_SELECTED_CLAIMS_CONTEXT_PRESERVATION_LINKS',prediction_pass=None,inherited_claims=n,new_claims=len(new),total_claims=len(claims),new_display_instances_checked=len(matches),old_files_copied_byte_identical=preserved,old_claim_table_prefix_exact=True,selected_context_constraints_pass=True,local_links_checked=links,no_new_empirical_experiment_or_figure=True,no_corpus_raw_source_coordinate_pixel_or_holdout_reads=True,all_owned_children_ended=True,same_agent_not_external_scholarly_review=True,pid=os.getpid(),parent_pid=os.getppid(),producer_pid=summary['pid'],bindings=bindings));print('E1051 separate metadata/context/claim/preservation/link audit PASS; internal unpublished edition only.')
if __name__=='__main__':main()
