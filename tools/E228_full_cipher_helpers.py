"""Known-key ambiguous-cipher controls; cached exact factors, no fitted changes."""
from fractions import Fraction as F
from collections import Counter
from tools.run_positional_inventory import load
from tools.E216_channel_helpers import books
from src.statistics.trigram_channel_graph import TrigramChannelGraph

class CachedTrigramChannelGraph(TrigramChannelGraph):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self._exact_factor_cache={}
    def history_factor(self,history,plain):
        if not isinstance(history,str) or not isinstance(plain,str):raise ValueError('literal supported history and plaintext')
        key=(history,plain)
        if key not in self._exact_factor_cache:self._exact_factor_cache[key]=super().history_factor(history,plain)
        return self._exact_factor_cache[key]

def models():
    book=books()['v2'];letters=load('results/E218/v1/letters.json');export=load('results/E221/v1/context_weights.json');result={}
    for lang in ('LA','EN'):
        weights={tuple(letters[v] for v in z['term']):F(*z['weight']) for z in export[lang]['3']}
        start={p[0]:w for p,w in weights.items() if len(p)==1};pair={p:w for p,w in weights.items() if len(p)==2};triple={p:w for p,w in weights.items() if len(p)==3}
        for rate in ('0','0.03'):result[lang,rate]=CachedTrigramChannelGraph(book,start,pair,F(0) if rate=='0' else F(3,100),triple)
    return result

def stats(rows):
    out=[]
    for lang in ('LA','EN'):
        for kind in ('natural','shuffled'):
            for rate in ('0','0.03'):
                for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                    rr=[z for z in rows if (z['language'],z['kind'],z['rate'],z['arm'])==(lang,kind,rate,arm)]
                    assert len(rr)==4
                    out.append(dict(language=lang,kind=kind,rate=rate,arm=arm,messages=4,target_characters=480,edit_errors=sum(z['edit_errors'] for z in rr),CER=sum(z['edit_errors'] for z in rr)/480,exact_messages=sum(z['exact'] for z in rr),old_bigram_edit_errors=sum(z['old_bigram_edit_errors'] for z in rr),old_bigram_exact_messages=sum(z['old_bigram_exact'] for z in rr),known_truth_missing=sum(not z['known_truth_retained'] for z in rr),mass_categories=dict(Counter(z['mass_certificate']['category'] for z in rr))))
    return out

def gates(rows,strata):
    def get(l,a):return next(z for z in strata if(z['language'],z['kind'],z['rate'],z['arm'])==(l,'natural','0.03',a))
    return dict(all_zero_exact=all(z['exact'] for z in rows if z['rate']=='0'),all_truth_retained=all(z['known_truth_retained'] for z in rows),matching_three_percent_each=all(get(l,'MATCHING_TRIGRAM')['CER']<=.03 for l in ('LA','EN')),matching_no_worse_bigram_each=all(get(l,'MATCHING_TRIGRAM')['edit_errors']<=get(l,'MATCHING_TRIGRAM')['old_bigram_edit_errors'] for l in ('LA','EN')),matching_better_other_each=all(get(l,'MATCHING_TRIGRAM')['CER']<get(l,'OTHER_LANGUAGE_TRIGRAM')['CER'] for l in ('LA','EN')),one_exact_loss_each=all(get(l,'MATCHING_TRIGRAM')['exact_messages']>=1 for l in ('LA','EN')))
