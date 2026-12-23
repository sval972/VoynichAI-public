def selected_indices(ledger,indices):
    if len(indices)!=len(set(indices)):raise ValueError('Duplicate row')
    for i in indices:
        if type(i) is not int or not 0<=i<len(ledger) or ledger[i]['row_index']!=i or ledger[i]['role']!='TRAIN':raise ValueError('Protected/invalid selection')
    return list(indices)
def materialize_train(f,ledger,indices):
    indices=selected_indices(ledger,indices)
    t=f.read_row_group(0,columns=['text','im'])
    # Never materialize the mixed full group; protected slots remain internal codec values.
    selected=t.take(indices);assert selected.num_rows==len(indices) and selected.column_names==['text','im']
    return selected.to_pylist()
