"""Only E1090's explicitly pinned parent supplies its selected runtime records."""
import re
PARENT='data/metadata/E1089_code_freeze.json'
def inherited(frozen,parent,parent_sha):
    assert type(frozen)is type(parent)is dict and 'runtime_files'not in frozen
    assert type(parent_sha)is str and re.fullmatch('[0-9a-f]{64}',parent_sha)and type(frozen['bindings'])is dict and frozen['bindings'][PARENT]==parent_sha
    rows=parent['runtime_files'];assert type(rows)is list and 0<len(rows)<=10000;seen=set()
    for row in rows:
        assert type(row)is dict and set(row)=={'path','sha256'}and type(row['path'])is str and row['path']and '\0'not in row['path']and type(row['sha256'])is str and re.fullmatch('[0-9a-f]{64}',row['sha256'])and row['path']not in seen;seen.add(row['path'])
    return rows
