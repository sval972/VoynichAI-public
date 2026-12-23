def allocate(rows,source_sha256,source_file):
    roles={'train':'TRAIN','val':'VAL','dev':'VAL','validation':'VAL','test':'FINAL'};out=[]
    for i,z in enumerate(rows):
        assert set(z)=={'shelfmark','gen_split'}
        group=z['shelfmark'];raw=z['gen_split'];valid=type(group) is str and bool(group.strip()) and type(raw) is str and raw in roles
        out.append(dict(id=source_sha256+':row'+str(i),row_index=i,source_file=source_file,source_directory='train',raw_shelfmark=group,raw_gen_split=raw,role=roles[raw] if valid else 'PROTECTED_UNKNOWN',page_writer_independence='UNKNOWN'))
    return out
