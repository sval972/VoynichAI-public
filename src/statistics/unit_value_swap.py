"""Oracle-informed, exact two-value swaps under a fixed word dictionary."""
def evaluate(encoded,truth,vocabulary,left,right):
    if left==right or left not in truth or right not in truth:raise ValueError('Two distinct observed units required')
    if any(type(u) is not int or type(v) is not str or not v for u,v in truth.items()) or len(truth)!=len(set(truth.values())):raise ValueError('Injective nonempty actual key required')
    if any(not row or any(u not in truth for u in row) for row in encoded):raise ValueError('Complete observed word units required')
    wordset=set(vocabulary);affected=[i for i,row in enumerate(encoded) if left in row or right in row];changed=[];tested=0
    for i in affected:
        row=encoded[i];parts=[truth[right] if u==left else truth[left] if u==right else truth[u] for u in row];word=''.join(parts);tested+=1
        if word not in wordset:return dict(classification='REFUSED_COMPLETE_DICTIONARY',units=[left,right],affected_word_indices=affected,first_negative_index=i,negative_reading=word,affected_rows_tested=tested,changed_word_indices=None)
        if word!=''.join(truth[u] for u in row):changed.append(i)
    return dict(classification='ADMISSIBLE_VALUE_SWAP',units=[left,right],affected_word_indices=affected,first_negative_index=None,negative_reading=None,affected_rows_tested=tested,changed_word_indices=changed)
