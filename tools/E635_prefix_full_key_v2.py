"""Retain a concrete full UD key on a weaker literal group prefix.

No new fresh-atom padding: projected partial keys may contain atoms absent
from the weaker observations. A single checked full key gives lower bound1.
"""
from tools.E626_independent_literals import certificate,ud

def retain_formal_full_key(key,s,source_formal):
    if source_formal is None:return None
    bindings=source_formal['full_bindings'];full=dict(bindings)
    assert len(full)==len(bindings) and set(full)==set(s['unit_inventory'])
    assert all(u in full and full[u]==v for u,v in key.items())
    assert certificate(full,s)['full_completion_count']==1 and ud(list(full.values()))
    return dict(full_bindings=[[u,full[u]] for u in s['unit_inventory']],UD_completion_lower_bound=1,actual_source_full_key_retained=True,no_new_weak_scope_fresh_padding=True,source_family_lower_bound_not_copied=True)
