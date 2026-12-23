from pathlib import Path
from collections import Counter
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','transfer_input_freeze','transfer_books_freeze','transfer_predictions_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E708_'+n+'.json')['bindings'])
def readgz(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
truths={t['group_start']:t for t in readgz('results/E708/v1/INPUT/truth_only.jsonl.gz')};books={b['start']:b for b in load('results/E708/v1/DESIGN/frozen_books.json')['books']};alphabet=load('results/E708/v1/DESIGN/frozen_books.json')['alphabet'];shift=dict(zip(alphabet,alphabet[1:]+alphabet[:1],strict=True));rows=[];errors=[];groups={}
for q in readgz('results/E708/v1/INPUT/requests.jsonl.gz'):
    path=Path('results/E708/v1/PREDICTIONS')/(q['query_id']+'.json.gz')
    if not path.exists():rows.append(dict(query_id=q['query_id'],status='UNRUN'));continue
    with gzip.open(path,'rt',encoding='utf8') as f:p=json.load(f)
    t=truths[q['group_start']];book=books[q['group_start']];inv={u:c for c,u in book['letter_to_unit'].items()};r=p.get('result');row={k:q[k] for k in ['query_id','group_start','K','association','identity_arm']};row.update(status=p['status'],forecast_status=p['forecast_status'])
    if r:
        maps=[m['mapping'] for m in r['partial_keys']];row.update(search_status=r['status'],partial_maps=len(maps),assignment_witnesses=r['found_assignment_count'],teacher_compatible_maps=sum(all(inv[u]==v for u,v in m.items()) for m in maps),rotated_compatible_maps=sum(all(shift[inv[u]]==v for u,v in m.items()) for m in maps))
    if 'forecast' in p:
        correct=wrong=abstain=0;positions=p['forecast']['positions'];assert len(positions)==len(t['probe_text']);origins=[]
        for source in t['source_records'][100:124]:
            s=source['projection'];offset=s['source_start_byte']
            for ch in s['projected_word']:origins.append(dict(source_span_index=source['source_span_index'],start_byte=offset,end_byte=offset+len(ch.encode('utf8'))));offset+=len(ch.encode('utf8'))
        for pos,ch,origin in zip(positions,t['probe_text'],origins,strict=True):
            emitted=pos['emitted_character'];outcome='ABSTAIN' if emitted is None else ('CORRECT' if emitted==ch else 'WRONG');correct+=outcome=='CORRECT';wrong+=outcome=='WRONG';abstain+=outcome=='ABSTAIN'
            if outcome!='CORRECT':errors.append(dict(query_id=q['query_id'],position=pos['position'],unit=pos['unit'],expected_character=ch,emitted_character=emitted,outcome=outcome,origin=origin))
        row.update(correct_emissions=correct,wrong_emissions=wrong,abstentions=abstain,total_positions=len(positions),fully_correct_stream=correct==len(positions),mapped_unit_counts=[len(m) for m in maps]);key=(q['K'],q['association'],q['identity_arm']);groups.setdefault(key,Counter()).update(dict(queries=1,correct_emissions=correct,wrong_emissions=wrong,abstentions=abstain,total_positions=len(positions)))
    rows.append(row)
out=Path('results/E708/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'all_query_outcomes.json',rows);dump(out/'per_condition_aggregates.json',[dict(K=k[0],association=k[1],identity_arm=k[2],**dict(v)) for k,v in sorted(groups.items())]);savegz(out/'all_errors_and_abstentions.jsonl.gz',errors);dump(out/'summary.json',dict(queries=len(rows),complete_searches=sum(r.get('search_status')=='COMPLETE' for r in rows),censored_searches=sum(r.get('search_status')=='CENSORED_NODE_LIMIT' for r in rows),fully_correct_streams=sum(r.get('fully_correct_stream',False) for r in rows),all_queries_single_partial_map=sum(r.get('partial_maps')==1 for r in rows),teacher_compatible_true_queries=sum(r.get('teacher_compatible_maps',0)>0 for r in rows if r.get('identity_arm')=='TRUE_WORDS'),rotated_compatible_shift_queries=sum(r.get('rotated_compatible_maps',0)>0 for r in rows if r.get('identity_arm')=='COHERENT_SHIFT'),error_abstention_rows=len(errors),clue_words_oracle=True,constructed_label_boundaries_oracle=True,no_native_or_botanical_reading=True));print(load(out/'summary.json'))
