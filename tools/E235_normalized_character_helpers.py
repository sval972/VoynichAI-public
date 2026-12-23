"""Frozen character-factor correction; no refitting or source selection."""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
from tools.run_positional_inventory import load
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph

def scaled_tables(start, pair, triple, scale):
    if isinstance(scale, bool) or not isinstance(scale, (int,F)) or scale<=0:
        raise ValueError('positive exact common character scale')
    out=[]
    for table in (start,pair,triple):
        if not isinstance(table,dict) or not table:raise ValueError('nonempty exact tables')
        if any(isinstance(v,bool) or not isinstance(v,(int,F)) or v<=0 for v in table.values()):
            raise ValueError('positive exact weights')
        out.append({k:F(v)*scale for k,v in table.items()})
    return tuple(out)

def graphs():
    from tools.E216_channel_helpers import books
    book=books()['v2'];letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');out={}
    for lang in ('LA','EN'):
        w={tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[lang]['3']}
        tables=scaled_tables({k[0]:v for k,v in w.items() if len(k)==1},{k:v for k,v in w.items() if len(k)==2},{k:v for k,v in w.items() if len(k)==3},F(1,23))
        for rate in ('0','0.03'):out[lang,rate]=SparseTrigramChannelGraph(book,tables[0],tables[1],F(rate),tables[2])
    return out

def strata(rows):
    out=[]
    for lang in ('LA','EN'):
        for kind in ('natural','shuffled'):
            for rate in ('0','0.03'):
                for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                    rr=[r for r in rows if (r['language'],r['kind'],r['rate'],r['arm'])==(lang,kind,rate,arm)]
                    assert len(rr)==4
                    out.append(dict(language=lang,kind=kind,rate=rate,arm=arm,messages=4,characters=480,edit_errors=sum(r['edit_errors'] for r in rr),CER=sum(r['edit_errors'] for r in rr)/480,exact_messages=sum(r['exact'] for r in rr),old_edit_errors=sum(r['old_edit_errors'] for r in rr),old_exact_messages=sum(r['old_exact'] for r in rr),improved_messages=sum(r['edit_errors']<r['old_edit_errors'] for r in rr),regressed_messages=sum(r['edit_errors']>r['old_edit_errors'] for r in rr),wrong_above_truth=sum(r['truth_vs_selected']=='selected_above' and not r['exact'] for r in rr),decoded_lengths=[r['decoded_length'] for r in rr]))
    return out

def gates(rows,groups):
    def get(l,arm):return next(g for g in groups if (g['language'],g['kind'],g['rate'],g['arm'])==(l,'natural','0.03',arm))
    match=[get(l,'MATCHING_TRIGRAM') for l in ('LA','EN')]
    return dict(all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_truth_retained=all(r['known_truth_retained'] for r in rows),no_worse_matching_each=all(g['edit_errors']<=g['old_edit_errors'] for g in match),strict_pooled_matching_improvement=sum(g['edit_errors'] for g in match)<sum(g['old_edit_errors'] for g in match),exact_messages_no_worse_each=all(g['exact_messages']>=g['old_exact_messages'] for g in match),matching_better_other_each=all(get(l,'MATCHING_TRIGRAM')['edit_errors']<get(l,'OTHER_LANGUAGE_TRIGRAM')['edit_errors'] for l in ('LA','EN')))
