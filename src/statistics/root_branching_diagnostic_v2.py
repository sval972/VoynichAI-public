from src.statistics.root_branching_diagnostic import root_rows as unordered_rows,profile
def root_rows(*args,**kwargs):
    rows=unordered_rows(*args,**kwargs)
    rows.sort(key=lambda r:(-r['width'],r['word'],r['rule_id']))
    for ordinal,row in enumerate(rows):row['ordinal']=ordinal
    return rows
