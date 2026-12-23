"""Independent block-equality/character tests, without producer shape construction."""
def accepted(word,root,e,operator,L):
    n=len(root);copied=[u==operator and operator is not None for u in root];k=sum(copied)
    r=next((i for i,is_copy in enumerate(copied) if not is_copy),n)
    if operator is None:r=0
    if len(word)%e:return False
    d=len(word)//e
    if not n<=d<=(n-k)*L+k:return False
    if k==n:return len(word)==e*n and all(c==word[0] for c in word)
    blocks=[word[i*d:(i+1)*d] for i in range(e)]
    suffix=blocks[0][r:]
    if not suffix:return False
    if r and len(set(blocks[0][:r]))!=1:return False
    for block in blocks[1:]:
        if block[r:]!=suffix or any(c!=suffix[-1] for c in block[:r]):return False
    return True
