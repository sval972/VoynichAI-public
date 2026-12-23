"""E054 checkpointed strict source extraction; no normalization/feature computation."""
import sys,time,traceback
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,prior_checks
from src.corpus.control_text_layers import parse_book

def main():
 reg=load('data/metadata/E054_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 prior=prior_checks();out=ROOT/'results/E054/v1';assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();paths=list(reg['input_hashes'])+['src/corpus/control_text_layers.py','tests/test_control_text_layers.py','tools/extract_control_text_layers.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=reg['sha256'],hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),native_text_accessed=False,language_statistics=False));complete=[]
 try:
  for source in load('results/E053/v1/source_inventory.json'):
   language,book=source['candidate'],source['book'];raw=(ROOT/source['path']).read_bytes().decode(source['encoding']);blocks,outside=parse_book(raw,language,book);assert [b['id'] for b in blocks]==source['verse_ids'];prefix=language+'_'+book;records=[dict(candidate=language,book=book,source_path=source['path'],source_sha256=source['sha256'],encoding=source['encoding'],**b) for b in blocks];savegz(out/(prefix+'_verses.jsonl.gz'),records);savegz(out/(prefix+'_outside.jsonl.gz'),outside);kinds=Counter(e['kind'] for b in blocks for e in b.get('events',b.get('segments',[])));foreign=[]
   for b in blocks:
    if language=='English' and any(0x0590<=ord(c)<=0x05ff or 0x0600<=ord(c)<=0x06ff for c in b['text']):foreign.append(b['id'])
    if language=='Hebrew' and any(c.isascii() and c.isalpha() for c in b['text']):foreign.append(b['id'])
   info=dict(candidate=language,book=book,verses=len(blocks),base_word_records=sum(len(b.get('base_words',[])) for b in blocks),event_counts=dict(sorted(kinds.items())),outside_spans=len(outside),foreign_script_alert_verse_ids=foreign,mixed_morphology_word_ids=[w['source_word_id'] for b in blocks for w in b.get('base_words',[]) if w['morphology_language']=='A'],ketiv_word_ids=[w['source_word_id'] for b in blocks for w in b.get('base_words',[]) if w['ketiv']],seconds=time.perf_counter()-start);complete.append(info);dump(out/'progress.json',dict(status='partial_completed_books',completed=complete));print(language,book,len(blocks),'complete',flush=True)
  size=sum(p.stat().st_size for p in out.iterdir());assert size<100000000;dump(out/'results.json',dict(status='complete_pending_independent_verification',created_utc=datetime.now(timezone.utc).isoformat(),books=complete,elapsed_seconds=time.perf_counter()-start,bytes_before_results=size,benchmark_ready=False));print('Complete',time.perf_counter()-start,'seconds')
 except Exception:dump(out/'failure.json',dict(status='failed_stop_interpretation',completed_books=complete,traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
