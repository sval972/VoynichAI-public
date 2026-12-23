from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.corpus.arabic_electronic import chunks,runs
OUT=Path('results/E115/v1');OUT.mkdir(parents=True,exist_ok=True);reg=load('data/metadata/E115_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and unicodedata.unidata_version==reg['unicode_version']
for p,h in reg['inputs'].items():assert sha(p)==h
roles={r['path']:r['role'] for r in reg['books']};nodes=readgz('results/E112/v1/nodes.jsonl.gz');ps=[r for r in nodes if r['tag']=='p' and roles[r['book_path']]=='FIT'];screen={r['path']:r for r in readgz('results/E113/v1/paragraphs.jsonl.gz')};paragraphs=[];ledger=[];pools={'INCLUSIVE':[],'UNMARKED_PARAGRAPHS':[]};summary={}
for p in ps:
 text=p['inclusive_text'];flags=dict(paragraph_literal_notation=any(c in '<>[]' for c in text),paragraph_annotation_ids=p['annotation_ids']);choice=any('/'+tag+'[' in a for a in p['annotation_ids'] for tag in ['choice','sic','corr']);views=['INCLUSIVE'] if not choice else []
 if not choice and screen[p['id']]['eligible']:views.append('UNMARKED_PARAGRAPHS')
 cc=chunks(text,reg['letters'],reg['removed_marks']);paragraphs.append(dict(path=p['id'],source_byte_start=p['byte_start'],source_byte_end=p['byte_end'],source_raw_sha256=p['raw_sha256'],book_path=p['book_path'],view_eligibility=views,choice_excluded=choice,**flags));ledger.extend(dict(paragraph=p['id'],book_path=p['book_path'],**flags,**r) for r in cc)
 for ri,run in enumerate(runs(cc)):
  for j in range(len(run)//4):
   rr=run[4*j:4*j+4];w=dict(segment_id=p['id']+'|run:'+str(ri),group_id=p['book_path'],start=4*j,content=[r['normalized_core'] for r in rr],chunk_ordinals=[r['ordinal'] for r in rr],paragraph_id=p['id'],**flags)
   for view in views:pools[view].append(w)
for view,pool in pools.items():
 savegz(OUT/(view+'_pool.jsonl.gz'),pool);pp=[p for p in paragraphs if view in p['view_eligibility']];ids={p['path'] for p in pp};ll=[r for r in ledger if r['paragraph'] in ids]
 summary[view]=dict(paragraphs=len(pp),surface_chunks=len(ll),eligible_chunks=sum(r['eligible'] for r in ll),windows=len(pool),groups={b:sum(r['group_id']==b for r in pool) for b,role in roles.items() if role=='FIT'},exclusion_reasons=dict(Counter(x for r in ll for x in r['reasons'])),unsupported_characters=dict(Counter(c for r in ll for c in r['unsupported'])),vowel_removals=sum(len(r['removed_vowels']) for r in ll),NFC_changed_chunks=sum(r['raw_core']!=r['nfc_core'] for r in ll),uncertain_paragraphs=sum(p['paragraph_literal_notation'] or bool(p['paragraph_annotation_ids']) for p in pp))
savegz(OUT/'FIT_paragraphs.jsonl.gz',paragraphs);savegz(OUT/'FIT_chunks.jsonl.gz',ledger);dump(OUT/'summary.json',dict(views=summary,fit_books=[b for b,role in roles.items() if role=='FIT'],fitting_only=True,calibration_evaluation_lexical_stats=False,main_holdout_used=False));print(load((OUT/'summary.json').as_posix()))
