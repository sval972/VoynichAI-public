"""Prepare matched operational files from immutable E313 originals, unexecuted."""
from pathlib import Path
import ast
worker=Path('tools/run_E313_historical_word_search.py').read_text(encoding='utf-8');assert worker.count('from src.statistics.exact_bounded_word_mode import ExactBoundedWordMode')==1;worker=worker.replace('E313','E315').replace('from src.statistics.exact_bounded_word_mode import ExactBoundedWordMode','from src.statistics.exact_writing_bound_word_mode import ExactWritingBoundWordMode as ExactBoundedWordMode');path=Path('tools/run_E315_matched_writing_bound_resource.py');assert not path.exists();path.write_text(worker,encoding='utf-8');ast.parse(worker)
audit=Path('tools/verify_E313_historical_word_search.py').read_text(encoding='utf-8');assert audit.count('from tools.E312_word_search_certificate_audit import SourceReference,audit_search')==1;audit=audit.replace('E313','E315').replace('from tools.E312_word_search_certificate_audit import SourceReference,audit_search','from tools.E314_writing_bound_certificate_audit import SourceReference,audit_writing_search as audit_search');needle="s=load(R/'summary.json');complete=sum(t=='COMPLETE' for t in statuses);";assert audit.count(needle)==1
# Compare unchanged common complete vectors, with allowed certificate label/bound
# differences kept explicit. Completion gate failure does not invalidate audit.
replacement="""before=load('results/E313/v1/summary.json');rescued=lost=common=0
for i in range(4):
 old=readgz(f'results/E313/v1/case_{i}.jsonl.gz')[0];new=readgz(R/f'case_{i}.jsonl.gz')[0];was=old['status']=='COMPLETE';now=new['status']=='COMPLETE';rescued+=int(now and not was);lost+=int(was and not now)
 if was and now:
  for field in ('mode','supported','winning_joint_mass'):assert old['analysis'][field]==new['analysis'][field]
  common+=1
s=load(R/'summary.json');complete=sum(t=='COMPLETE' for t in statuses);"""
audit=audit.replace(needle,replacement);audit=audit.replace("pred=dict(all_four_historical_word_searches_complete=complete==4,","pred=dict(all_four_historical_word_searches_complete=complete==4,at_least_one_rescued_zero_lost=rescued>=1 and lost==0,");audit=audit.replace("limited=4-complete,case_statuses=statuses,certificates=checked,","limited=4-complete,case_statuses=statuses,certificates=checked,rescued=rescued,lost=lost,common_complete=common,");path=Path('tools/verify_E315_matched_writing_bound_resource.py');assert not path.exists();path.write_text(audit,encoding='utf-8');ast.parse(audit)
# Producer descriptive comparison is used only after all new cases are saved.
path=Path('tools/run_E315_matched_writing_bound_resource.py');worker=path.read_text(encoding='utf-8');worker=worker.replace('load,dump,sha,savegz','load,dump,sha,savegz,readgz');needle='complete=sum(r[\'status\']==\'COMPLETE\' for r in records);';assert worker.count(needle)==1
replacement="""before=load('results/E313/v1/summary.json');rescued=lost=0
for i,r in enumerate(records):
 old=readgz(f'results/E313/v1/case_{i}.jsonl.gz')[0];was=old['status']=='COMPLETE';now=r['status']=='COMPLETE';rescued+=int(now and not was);lost+=int(was and not now)
complete=sum(r['status']=='COMPLETE' for r in records);"""
worker=worker.replace(needle,replacement).replace('pred=dict(all_four_historical_word_searches_complete=complete==4,','pred=dict(all_four_historical_word_searches_complete=complete==4,at_least_one_rescued_zero_lost=rescued>=1 and lost==0,').replace('complete=complete,limited=4-complete,case_statuses=','complete=complete,limited=4-complete,rescued=rescued,lost=lost,case_statuses=');path.write_text(worker,encoding='utf-8');ast.parse(worker);print('E315 matched operational files prepared; no resource execution')
