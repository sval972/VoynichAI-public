"""Infer injective nonempty literal-string expansions from exact word cribs.

Cribs are supplied hypotheses, not recovered meanings. Caps are conservative.
"""
def solve_cribs(encoded, plaintext, max_expansion=16, max_nodes=50000,
                max_solutions=128, forbidden=None):
    if len(encoded)!=len(plaintext) or not encoded:
        raise ValueError('Nonempty aligned word lists required')
    if any(type(v) is not int or v<1 for v in [max_expansion,max_nodes,max_solutions]):
        raise ValueError('Positive integer search bounds required')
    if any(type(w) is not str or not w for w in plaintext):
        raise ValueError('Nonempty literal plaintext required')
    if any(not row or any(type(v) is not int or v<0 for v in row) for row in encoded):
        raise ValueError('Nonempty opaque nonnegative integer-unit sequences required')
    blocked={k:set(v) for k,v in (forbidden or {}).items()}
    key={};used=set();solutions=[];nodes=0;censored=False
    def visit(word,pos,offset):
        nonlocal nodes,censored
        if censored:return
        if nodes>=max_nodes:censored=True;return
        nodes+=1
        if word==len(encoded):
            solutions.append([[u,key[u]] for u in sorted(key)])
            if len(solutions)>=max_solutions:censored=True
            return
        units,text=encoded[word],plaintext[word]
        if pos==len(units):
            if offset==len(text):visit(word+1,0,0)
            return
        unit=units[pos]
        if unit in key:
            value=key[unit]
            if text.startswith(value,offset):visit(word,pos+1,offset+len(value))
            return
        remaining=len(units)-pos-1
        ceiling=min(max_expansion,len(text)-offset-remaining)
        for length in range(1,ceiling+1):
            value=text[offset:offset+length]
            if value in used or value in blocked.get(unit,set()):continue
            key[unit]=value;used.add(value)
            visit(word,pos+1,offset+length)
            used.remove(value);del key[unit]
            if censored:return
    visit(0,0,0)
    return dict(status='CENSORED' if censored else 'COMPLETE',nodes=nodes,
                solutions=solutions,solutions_found=len(solutions),
                model_unique_key=not censored and len(solutions)==1,
                historical_truth_not_certified=True)
