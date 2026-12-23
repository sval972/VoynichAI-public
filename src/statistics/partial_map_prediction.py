"""Forward equations under a SAVED partial map; never infer missing values."""
def predict_word(word,symbols,units,partial,teacher):
    if not isinstance(word,str) or not word:raise ValueError('Nonempty literal word required')
    if len(symbols)!=len(units) or len(set(symbols))!=len(symbols) or len(set(units))!=len(units) or any(not isinstance(s,str) or len(s)!=1 for s in symbols):
        raise ValueError('Literal codepoint bijection required')
    lookup=dict(zip(symbols,units));p=dict(partial);t=dict(teacher)
    if len(p)!=len(partial) or len(t)!=len(teacher) or set(t)!=set(units) or not set(p)<=set(units):
        raise ValueError('Invalid map inventory')
    if any(not isinstance(s,str) or not s for s in list(p.values())+list(t.values())):
        raise ValueError('Nonempty codewords required')
    unknown=sorted(set(word)-set(lookup))
    if unknown:return dict(status='TEACHER_UNDEFINED',unknown_characters=unknown,word_units=None,missing_units=None,wrong_assigned_units=None,prediction=None,truth=None)
    seq=[lookup[c] for c in word];missing=sorted(set(seq)-set(p));wrong=sorted({u for u in seq if u in p and p[u]!=t[u]})
    truth=''.join(t[u] for u in seq)
    prediction=None if missing else ''.join(p[u] for u in seq)
    return dict(status='ABSTAIN_UNASSIGNED' if missing else 'EXACT' if prediction==truth else 'WRONG',
        unknown_characters=[],word_units=seq,missing_units=missing,wrong_assigned_units=wrong,
        prediction=prediction,truth=truth)

