from fractions import Fraction as F
from tools.run_positional_inventory import load
from tools.E216_channel_helpers import books
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph

def factory(book,weights,rate,normalized):
    if type(normalized)is not bool:raise ValueError('literal normalized flag')
    scale=F(1,23) if normalized else F(1)
    return LengthConditionedChannelGraph(book,{p[0]:w*scale for p,w in weights.items() if len(p)==1},{p:w*scale for p,w in weights.items() if len(p)==2},rate,{p:w*scale for p,w in weights.items() if len(p)==3})

def graphs():
    book=books()['v2'];letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');out={}
    for model in ('LA','EN'):
        w={tuple(letters[i] for i in z['term']):F(*z['weight']) for z in export[model]['3']}
        for rate in ('0','0.03'):
            for normalized in (True,False):out[model,rate,normalized]=factory(book,w,F(rate),normalized)
    return out

def strata(rows):
    out=[]
    for lang in ('LA','EN'):
        for kind in ('natural','shuffled'):
            for rate in ('0','0.03'):
                for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                    rr=[r for r in rows if r['normalized'] and (r['language'],r['kind'],r['rate'],r['arm'])==(lang,kind,rate,arm)];assert len(rr)==4
                    out.append(dict(language=lang,kind=kind,rate=rate,arm=arm,messages=4,characters=480,edit_errors=sum(r['edit_errors'] for r in rr),exact_messages=sum(r['exact'] for r in rr),old_edit_errors=sum(r['old_edit_errors'] for r in rr),old_exact_messages=sum(r['old_exact'] for r in rr),improved_messages=sum(r['edit_errors']<r['old_edit_errors'] for r in rr),regressed_messages=sum(r['edit_errors']>r['old_edit_errors'] for r in rr)))
    return out

def gates(rows,groups):
    match=[g for g in groups if(g['kind'],g['rate'],g['arm'])==('natural','0.03','MATCHING_TRIGRAM')];assert len(match)==2
    return dict(all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_truth_retained=all(r['known_truth_retained'] for r in rows),all_supplied_lengths_respected=all(r['decoded_length']==120 for r in rows),matching_no_worse_each=all(g['edit_errors']<=g['old_edit_errors'] for g in match),strict_pooled_matching_improvement=sum(g['edit_errors'] for g in match)<2,all_eight_natural_matching_exact=sum(g['exact_messages'] for g in match)==8,matching_exact_count_no_worse_each=all(g['exact_messages']>=g['old_exact_messages'] for g in match))

def rescale_record(record,normalized):
    result=dict(record);L=result['plaintext_length']
    for f in ('total_weight','best_path_weight','selected_stream_weight'):
        if result[f] is not None:result[f]=F(*result[f])*(F(1,23)**L if normalized else F(23)**L)
    return result
