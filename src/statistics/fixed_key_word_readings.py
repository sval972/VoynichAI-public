"""All literal word/raw pairs for a supplied full key. No key search."""

def fixed_key_readings(spec,full_key,word_identities=()):
    fields={'unit_inventory','atom_alphabet','plaintext_words','observed_option_groups','max_codeword_length'}
    if not isinstance(spec,dict) or set(spec)!=fields:raise ValueError('Bare original five-field model')
    units=spec['unit_inventory'];alphabet=spec['atom_alphabet'];L=spec['max_codeword_length'];words=spec['plaintext_words'];groups=spec['observed_option_groups']
    if type(L) is not int or L not in (1,2) or not 1<=len(units)<=64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Qualified distinct units/L1-L2 required')
    if not 1<=len(alphabet)<=4096 or len(set(alphabet))!=len(alphabet) or any(type(a) is not str or len(a)!=1 or 0xd800<=ord(a)<=0xdfff for a in alphabet):raise ValueError('Literal distinct scalar alphabet')
    if not isinstance(full_key,(list,tuple)) or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or type(p[1]) is not str for p in full_key):raise ValueError('Literal full key rows')
    key=dict(full_key);aset=set(alphabet)
    if len(key)!=len(full_key) or set(key)!=set(units) or len(set(key.values()))!=len(key) or any(not 1<=len(v)<=L or not set(v)<=aset for v in key.values()):raise ValueError('Complete original injective key required')
    if not isinstance(words,(list,tuple)) or len(words)>100000 or any(not isinstance(w,(list,tuple)) or not 1<=len(w)<=32 or any(type(u) is not int or u not in key for u in w) for w in words):raise ValueError('Bounded literal dictionary')
    if not isinstance(groups,(list,tuple)) or len(groups)>128 or any(not isinstance(g,(list,tuple)) or any(type(raw) is not str or not 1<=len(raw)<=64 or not set(raw)<=aset for raw in g) for g in groups):raise ValueError('Bounded literal raw alternatives')
    if not isinstance(word_identities,(list,tuple)) or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or type(p[1]) is not int or not 0<=p[0]<len(groups) or not 0<=p[1]<len(words) for p in word_identities):raise ValueError('Literal group/word identities')
    hints=dict(word_identities)
    if len(hints)!=len(word_identities):raise ValueError('Distinct hinted groups')
    byraw={}
    for wi,w in enumerate(words):
        raw=''.join(key[u] for u in w);byraw.setdefault(raw,[]).append(wi)
    readings=[]
    for gi,options in enumerate(groups):
        pairs=[[ri,wi] for ri,raw in enumerate(options) for wi in byraw.get(raw,[]) if gi not in hints or wi==hints[gi]];readings.append(pairs)
    return dict(status='FIXED_KEY_COMPATIBLE' if all(readings) else 'FIXED_KEY_INCOMPATIBLE',
                readings_by_group=readings,candidate_pairs_by_group=list(map(len,readings)),
                candidate_word_ids_by_group=[len({wi for ri,wi in pairs}) for pairs in readings],
                candidate_raw_indices_by_group=[len({ri for ri,wi in pairs}) for pairs in readings],
                groups_without_candidate=[gi for gi,pairs in enumerate(readings) if not pairs],
                complete_supplied_key_only=True,no_parent_exclusion_uniqueness_or_search=True)
