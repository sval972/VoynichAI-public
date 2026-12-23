"""E055 checkpointed preparation, without features or classifier."""
import sys,time,traceback,unicodedata
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.corpus.control_views import VIEWS,ROLES,transform_verse,select_blocks
def main():
 reg=load('data/metadata/E055_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 prior=prior_checks();out=ROOT/'results/E055/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=['src/corpus/control_views.py','tools/build_control_views.py','tests/test_control_views.py']
 dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},unicode_version=unicodedata.unidata_version,prior_unique_hash_checks=len(prior),native_text_accessed=False));summaries=[];selection=[]
 try:
  for path in sorted(reg['input_hashes']):
   source=readgz(path);rows=[dict(layer_path=path,layer_sha256=reg['input_hashes'][path],**transform_verse(r)) for r in source];lang,book=rows[0]['candidate'],rows[0]['book'];savegz(out/f'{lang}_{book}_tokens.jsonl.gz',rows);views=[]
   for view in VIEWS[lang]:
    chosen=dict(candidate=lang,book=book,role=ROLES[book],view=view,**select_blocks(rows,view,ROLES[book]));selection.append(chosen);views.append(dict(view=view,eligible_nonempty=chosen['available'],zero_outputs=sum(not t['outputs'][view] for r in rows for t in r['tokens']),selected_tokens=sum(len(b['words']) for b in chosen['blocks']),pass_gate=chosen['pass_gate']))
   tokens=[t for r in rows for t in r['tokens']];summaries.append(dict(candidate=lang,book=book,role=ROLES[book],verses=len(rows),input_tokens=len(tokens),ineligible_tokens=sum(not t['eligible'] for t in tokens),mixed_verse_ids=[r['verse_id'] for r in rows if r['mixed_flag_ids']],delimiters=sum(len(r['delimiters']) for r in rows),views=views));dump(out/'progress.json',summaries);print(lang,book,'complete',flush=True)
  savegz(out/'selected_blocks.jsonl.gz',selection);size=sum(p.stat().st_size for p in out.iterdir());assert size<100000000
  dump(out/'results.json',dict(status='complete_pending_independent_verification',books=summaries,corpus_preparation_gate=all(x['pass_gate'] for x in selection),benchmark_validated=False,elapsed_seconds=time.perf_counter()-start,bytes_before_results=size));print('complete',time.perf_counter()-start,'seconds')
 except Exception:dump(out/'failure.json',dict(traceback=traceback.format_exc(),completed=summaries));raise
if __name__=='__main__':main()
