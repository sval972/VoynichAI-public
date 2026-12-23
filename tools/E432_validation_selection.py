"""Only the complete metadata-frozen VAL role may enter this evaluation."""
def selected_validation(ledger,indices):
    expected=[r['row_index'] for r in ledger if r['role']=='VAL']
    if list(indices)!=expected or len(set(indices))!=len(indices) or not indices:raise ValueError('Require all fixed VAL rows in source order')
    for i in indices:
        if type(i) is not int or i<0 or i>=len(ledger) or ledger[i]['row_index']!=i or ledger[i]['role']!='VAL':raise ValueError('Invalid evaluation row')
    return list(indices)
def materialize_validation(f,ledger,indices):
    indices=selected_validation(ledger,indices);mixed=f.read_row_group(0,columns=['text','im']);selected=mixed.take(indices)
    if selected.num_rows!=len(indices) or selected.column_names!=['text','im']:raise ValueError('Unexpected selected Arrow table')
    return selected.to_pylist()
