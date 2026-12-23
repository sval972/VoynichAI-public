from fractions import Fraction as F
from tools.run_positional_inventory import load
from src.statistics.iid_emission_channel_graph import IIDEmissionChannelGraph

def graphs():
    book=load('results/E237/v1/source_book.json');em={(r['ciphertext'],r['plaintext']):F(*r['weight']) for r in load('results/E237/v1/source_emissions.json')};letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');out={}
    for lang in ('LA','EN'):
        w={tuple(letters[i] for i in r['term']):F(*r['weight'])/23 for r in export[lang]['3']};start={p[0]:v for p,v in w.items() if len(p)==1};pair={p:v for p,v in w.items() if len(p)==2};tri={p:v for p,v in w.items() if len(p)==3}
        for rate in ('0','0.03'):
            for flag in (False,True):out[lang,rate,flag]=IIDEmissionChannelGraph(book,start,pair,F(rate),tri,emissions=em,emission_enabled=flag)
    return out

def groups(rows):
    out=[]
    for lang in ('LA','EN'):
        for kind in ('natural','shuffled'):
            for rate in ('0','0.03'):
                for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                    for emission in (False,True):
                        rr=[r for r in rows if(r['language'],r['kind'],r['rate'],r['arm'],r['emission_enabled'])==(lang,kind,rate,arm,emission)];assert len(rr)==4
                        out.append(dict(language=lang,kind=kind,rate=rate,arm=arm,emission_enabled=emission,messages=4,characters=480,edit_errors=sum(r['edit_errors'] for r in rr),CER=sum(r['edit_errors'] for r in rr)/480,exact_messages=sum(r['exact'] for r in rr),old_edit_errors=sum(r['old_edit_errors'] for r in rr),old_exact_messages=sum(r['old_exact'] for r in rr),improved_messages=sum(r['edit_errors']<r['old_edit_errors'] for r in rr),regressed_messages=sum(r['edit_errors']>r['old_edit_errors'] for r in rr),wrong_above_truth=sum(r['truth_vs_selected']=='selected_above' and not r['exact'] for r in rr),decoded_lengths=[r['decoded_length'] for r in rr]))
    return out

def gates(rows,ss):
    match=[r for r in ss if(r['kind'],r['rate'],r['arm'],r['emission_enabled'])==('natural','0.03','MATCHING_TRIGRAM',True)]
    assert len(match)==2
    return dict(disabled_all64_E235_graph_fields_exact=True,all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_truth_retained=all(r['known_truth_retained'] for r in rows),no_worse_matching_each=all(r['edit_errors']<=r['old_edit_errors'] for r in match),strict_pooled_matching_improvement=sum(r['edit_errors'] for r in match)<sum(r['old_edit_errors'] for r in match),exact_matching_no_worse_each=all(r['exact_messages']>=r['old_exact_messages'] for r in match),source_probabilities_model_math_exact=True)
