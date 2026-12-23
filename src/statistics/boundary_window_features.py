"""Exact finite source-window features; no new vocabulary or normalization."""
from collections import defaultdict,Counter

def feature_keys(parameters):
    e=parameters['exponent'];k=parameters['copy_positions'];t=parameters['literal_positions'];r=parameters['initial_copy_outputs']
    if not t:return [('HOMOGENEOUS',e,k,0)] if k else []
    return [('POWER' if r==0 else 'CARRY',e,d,r) for d in range(parameters['minimum_block_length'],parameters['maximum_block_length']+1) if d>r]

def feature_matches(text,key):
    mode,e,d,r=key
    if len(text)!=e*d or not text:return False
    if mode=='HOMOGENEOUS':return len(set(text))==1
    if mode=='POWER':return text==text[:d]*e
    if mode=='CARRY':
        tail=text[r:d]
        return bool(tail) and text==text[0]*r+tail+(tail[-1]*r+tail)*(e-1)
    raise ValueError('Unknown feature mode')

def window_denominators(run,length):
    whole=sum(len(w['text'])==length for w in run['words']);inside=sum(max(0,len(w['text'])-length+1) for w in run['words']);total=max(0,len(run['joined_text'])-length+1)
    return dict(WHOLE_WORD=whole,INTRA_WORD_FRAGMENT=inside-whole,WHITESPACE_CROSSING=total-inside)

def matching_windows(run,features):
    bylength=defaultdict(list)
    for i,key in enumerate(features):bylength[key[1]*key[2]].append((i,key))
    text=run['joined_text']
    for length,questions in sorted(bylength.items()):
        for a in range(len(text)-length+1):
            window=text[a:a+length];matched=[i for i,key in questions if feature_matches(window,key)]
            if matched:yield dict(run_index=run['run_index'],joined_interval=[a,a+length],literal_text=window,feature_ids=matched)
