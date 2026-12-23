import random
VIEWS=('AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED')

def inventories(rows):
    out={v:{} for v in VIEWS}
    for r in rows:
        v=r['view']
        if v not in out:raise ValueError('Unexpected source view')
        for e in r['candidates']:
            word=e['word'];count=e['fit_count']
            if not isinstance(word,str) or not word or type(count) is not int or count<1:raise ValueError('Literal source word and positive count required')
            if word in out[v]:raise ValueError('Duplicate source word entry')
            out[v][word]=count
    if any(not d for d in out.values()):raise ValueError('Missing fitting source view')
    return {v:[dict(word=w,fit_count=c) for w,c in sorted(d.items())] for v,d in out.items()}

def select_words(words,seed):
    pool=sorted(set(w for w in words if 4<=len(w)<=6));random.Random(seed).shuffle(pool)
    if len(pool)<6:raise ValueError('Six eligible distinct source words required')
    chosen=[pool[0]];used=set(chosen[0]);rank={w:i for i,w in enumerate(pool)}
    while len(chosen)<6:
        remaining=[w for w in pool if w not in chosen]
        word=min(remaining,key=lambda w:(len(set(w)-used),-len(set(w)&used),rank[w]));chosen.append(word);used.update(word)
    return chosen

def build_case(view,index,entries):
    vi=VIEWS.index(view);words=[e['word'] for e in entries];chosen=select_words(words,737700+100*vi+index);alphabet=sorted(set(''.join(words)));glyphs=[chr(0xE000+i) for i in range(len(alphabet))]
    random.Random(847700+100*vi+index).shuffle(glyphs);encode=dict(zip(alphabet,glyphs));queries=[''.join(encode[c] for c in w) for w in chosen];used=sorted(set(''.join(chosen)));truth=sorted([[encode[c],c] for c in used]);case_id=view+'_'+str(index).zfill(2)
    return dict(case_id=case_id,view=view,index=index,queries=queries),dict(case_id=case_id,selected_plain_words=chosen,full_encoding_key=[[c,encode[c]] for c in alphabet],true_observed_partial_key=truth,source_selection_seed=737700+100*vi+index,encoding_seed=847700+100*vi+index,used_source_characters=len(used),full_source_characters=len(alphabet))

def omission_runs(case,truth):
    return [dict(run_id=case['case_id']+'_positive',case_id=case['case_id'],view=case['view'],queries=case['queries'],omitted_word=None,omission_slot=None)]+[dict(run_id=case['case_id']+'_omit_'+str(i),case_id=case['case_id'],view=case['view'],queries=case['queries'],omitted_word=w,omission_slot=i) for i,w in enumerate(truth['selected_plain_words'])]
