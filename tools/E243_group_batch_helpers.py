from hashlib import sha256
from collections import Counter

ALPHABET='abcdefghilmnopqrstuvxyz'

def validate(messages,roles):
    indexed={}
    for i,m in enumerate(messages):
        if m['language'] not in ('LA','EN') or m['kind'] not in ('natural','shuffled'):raise ValueError('declared source/kind only')
        r=roles[m['language']];group=m['group']
        if group not in r['selected_probe_groups'] or group in r['context_fit'] or m['language']=='LA' and group=='16':raise ValueError('immutable permitted probe group only')
        if not isinstance(m['truth'],str) or len(m['truth'])!=120 or set(m['truth'])-set(ALPHABET):raise ValueError('unchanged canonical120letter stream')
        if m['prefix_start']!=0 or m['prefix_end']!=120:raise ValueError('original sourceprefix only')
        if not isinstance(m['message_id'],str) or not m['message_id'] or not isinstance(m['paragraph_id'],str) or not isinstance(m['eligible_span_ids'],list) or not isinstance(m['normalized_source_sha256'],str) or len(m['normalized_source_sha256'])!=64:raise ValueError('literal source provenance')
        k=(m['message_id'],m['kind'])
        if k in indexed:raise ValueError('duplicate message/kind')
        indexed[k]=i
    for m in messages:
        peer=indexed.get((m['message_id'],'shuffled' if m['kind']=='natural' else 'natural'))
        if peer is None:raise ValueError('retained natural/shuffled pair required')
        other=messages[peer]
        if any(m[k]!=other[k] for k in ('message_id','language','group','paragraph_id','eligible_span_ids','normalized_source_sha256','prefix_start','prefix_end')) or Counter(m['truth'])!=Counter(other['truth']):raise ValueError('original pair provenance/multiset')
    return indexed

def selection(messages,roles,previous_ids):
    indexed=validate(messages,roles);known={m['message_id'] for m in messages}
    if not set(previous_ids)<=known:raise ValueError('previous message must have exact original source')
    used={l:{m['group'] for m in messages if m['language']==l and m['message_id'] in previous_ids} for l in ('LA','EN')};out=[];inventory=[]
    for lang in ('LA','EN'):
        groups={}
        for i,m in enumerate(messages):
            if m['language']==lang and m['kind']=='natural' and m['group'] not in used[lang]:groups.setdefault(m['group'],i)
        ranked=sorted(groups,key=lambda g:(sha256(('E243|'+lang+'|'+g).encode()).hexdigest(),g))
        inventory.append(dict(language=lang,excluded_previous_groups=sorted(used[lang]),available_groups=ranked,selected_groups=ranked[:4],shortage=max(0,4-len(ranked))))
        for rank,group in enumerate(ranked[:4]):
            i=groups[group];m=messages[i];out.append(dict(language=lang,group=group,rank=rank,message_id=m['message_id'],natural_message_index=i,shuffled_message_index=indexed[m['message_id'],'shuffled']))
    return inventory,out

def unit_index(message_index,rate):
    if type(message_index)is not int or message_index<0 or rate not in ('0','0.03'):raise ValueError('literal original message index/rate')
    return 4*message_index+2+(rate=='0.03')

def retained(tokens,target,book,rate):
    if not isinstance(tokens,list) or any(not isinstance(t,str) or not t for t in tokens) or not isinstance(target,str) or rate not in ('0','0.03'):raise ValueError('literal streams/rate')
    starts={0}
    for token in tokens:
        dp={0:set(starts)}
        for pos in range(len(token)):
            for j in dp.get(pos,()):
                for glyph,values in book.items():
                    if not token.startswith(glyph,pos):continue
                    end=pos+len(glyph)
                    if rate=='0' and (pos!=0 or end!=len(token)):continue
                    for plain in values:
                        if target.startswith(plain,j):dp.setdefault(end,set()).add(j+len(plain))
        starts=dp.get(len(token),set())
    return len(target) in starts
