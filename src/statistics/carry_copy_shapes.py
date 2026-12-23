"""Necessary repeated-block shapes with one copy unit and free incoming memory."""
def shape_parameters(root,exponent,operator,L):
    if not root or type(exponent) is not int or exponent<2 or type(L) is not int or L<1:
        raise ValueError('Nonempty root, exponent>=2 and positive integer bound required')
    n=len(root);k=sum(u==operator for u in root) if operator is not None else 0;r=0
    if operator is not None:
        for u in root:
            if u!=operator:break
            r+=1
    return dict(root_units=list(root),exponent=exponent,operator=operator,L=L,
                root_length=n,copy_units_per_root=k,initial_copy_run=r,
                minimum_block_length=n,maximum_block_length=L*n-(L-1)*k,
                all_copy=k==n)

def accepts_shape(word,p):
    e=p['exponent'];d,remainder=divmod(len(word),e)
    if remainder or not p['minimum_block_length']<=d<=p['maximum_block_length']:
        return False
    if p['all_copy']:
        return len(word)==e*p['root_length'] and len(set(word))==1
    r=p['initial_copy_run'];tail=word[r:d]
    if not tail:return False
    first=word[0]*r+tail
    later=tail[-1]*r+tail
    return word==first+later*(e-1)

def shape_signature(p):
    return (p['exponent'],p['root_length'],p['copy_units_per_root'],
            p['initial_copy_run'],p['L'],p['all_copy'])
