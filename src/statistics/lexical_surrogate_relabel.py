"""Independent fixed label permutations, preserving the exact CSP."""
import copy,hashlib

def relabel(adapter,seed):
    if type(seed) is not int or seed<0:raise ValueError('Nonnegative exact seed required')
    result=copy.deepcopy(adapter)
    cipher_order=sorted(adapter['cipher_bridge'],key=lambda pair:(hashlib.sha256(f'E534_CIPHER_V1\0{seed}\0{pair[0]}'.encode('utf8')).hexdigest(),pair[0]))
    plain_order=sorted(adapter['plain_bridge'],key=lambda pair:(hashlib.sha256(f'E534_LEXICON_V1\0{seed}\0{pair[0]}'.encode('utf8')).hexdigest(),pair[0]))
    cipher={old:chr(0xE000+i) for i,(_,old) in enumerate(cipher_order)};plain={old:chr(0xF0000+i) for i,(_,old) in enumerate(plain_order)}
    result['cipher_bridge']=[[u,cipher[c]] for u,c in adapter['cipher_bridge']];result['plain_bridge']=[[u,plain[c]] for u,c in adapter['plain_bridge']];result['queries']=[''.join(cipher[c] for c in q) for q in adapter['queries']];result['dictionary']=[''.join(plain[c] for c in w) for w in adapter['dictionary']]
    for row in result['vocabulary_rows']:row['surrogate']=''.join(plain[c] for c in row['surrogate'])
    result['surrogate_presentation']=dict(seed=seed,cipher_hash_domain='E534_CIPHER_V1',plaintext_hash_domain='E534_LEXICON_V1',not_actual_key_or_score_selected=True)
    return result
