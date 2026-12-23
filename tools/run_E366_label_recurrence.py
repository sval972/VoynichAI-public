from pathlib import Path
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.run_anchor_transcription import select_pages
from src.corpus.ivtff import parse_ivtff,folio_group
from tools.E366_label_recurrence import hits,corroborated,summarize
reg=load('data/metadata/E366_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
suite=unittest.defaultTestLoader.discover('tests',pattern='test_E366_label_recurrence.py');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==8
O=Path('results/E366/v1');assert not O.exists();O.mkdir(parents=True)
dump(O/'fixtures.json',dict(tests=8,failures=0,errors=0))
start=time.perf_counter();rows=[];all_hits=[];checkpoints=[];split=load('data/metadata/folio_split.json')
for source,path in reg['sources'].items():
    chosen=select_pages(Path(path).read_text(encoding='utf-8-sig'),reg['allowed_pages'][source]);n=0
    for page in reg['allowed_pages'][source]:
        assert split[folio_group(page)]['split']=='train'
        text,pos=chosen[page];batch,_=parse_ivtff(text,source,sha(path))
        for r in batch:
            assert r['split']=='train' and r['page']==page
            r['source_line_start']=pos[r['source_line_start']-1];r['source_line_end']=pos[r['source_line_end']-1]
            rows.append(r);all_hits.extend(hits(r));n+=1
        checkpoints.append(dict(source_id=source,page=page,selected_rows_so_far=n,seconds=time.perf_counter()-start))
        dump(O/'checkpoints.json',checkpoints);assert time.perf_counter()-start<=reg['math_seconds_cap']
savegz(O/'TRAIN_source_row_ledger.jsonl.gz',rows)
pairs=corroborated(all_hits);summary=summarize(all_hits,pairs)
dump(O/'all_exact_hits.json',all_hits);dump(O/'all_paired_positions.json',pairs);dump(O/'summary.json',summary)
assert any(p['locus_id']=='f71r.2' and p['kind']=='complete_pair' and p['corroborated'] for p in pairs)
pred=dict(G1='PENDING_INDEPENDENT',G2='PASS' if len(summary['shared']['complete_pair']['corroborated_groups'])>=2 else 'FAIL',G3='PASS' if len(summary['shared']['arar']['corroborated_groups'])>=2 else 'FAIL',G4='PASS' if len(summary['shared']['oteos']['corroborated_groups'])>=2 else 'FAIL')
dump(O/'predictions.json',pred)
dump(Path('data/metadata/E366_TRAIN_exposure.json'),dict(original_split_sha256=sha('data/metadata/folio_split.json'),source_sha256={s:sha(p) for s,p in reg['sources'].items()},allowed_pages=reg['allowed_pages'],selected_rows=len(rows),exact_candidates=len(all_hits),reused_exploratory_TRAIN_only=True,no_protected_locus_parsed=True,no_new_image_or_meaning=True))
assert sum(p.stat().st_size for p in O.rglob('*') if p.is_file())<=reg['new_artifact_cap_bytes']
print(dict(selected_rows=len(rows),exact_candidates=len(all_hits),summary=summary,predictions=pred,seconds=time.perf_counter()-start))
