"""Literal certificate validation without importing extension producer."""
import math
def verify_agreement(units,alphabet,partial,teacher,requested,r,L=2):
    p=dict(partial);t=dict(teacher);D=sum(len(alphabet)**ell for ell in range(1,L+1));inconsistent=any(u in p and p[u]!=t[u] for u in requested) or any(v==t[u] and other!=u for u in requested for other,v in p.items())
    if inconsistent:
        assert r['status']=='AGREEMENT_EXTENSION_CONFLICT' and r['full_key'] is None and r['completion_count']==0;w=r['conflict']
        if r['reason']=='UNIT_DISAGREEMENT':assert w['unit'] in requested and p[w['unit']]==w['partial_code'] and t[w['unit']]==w['teacher_code'] and w['partial_code']!=w['teacher_code']
        else:assert r['reason']=='CODEWORD_OWNERSHIP_CONFLICT' and w['requested_unit'] in requested and w['partial_owner']!=w['requested_unit'] and p[w['partial_owner']]==t[w['requested_unit']]==w['code']
    else:
        assert r['status']=='AGREEMENT_EXTENSION_EXISTS' and r['conflict'] is None and r['reason'] is None;full=dict(r['full_key']);merged=p|{u:t[u] for u in requested}
        assert len(full)==len(r['full_key'])==len(units) and set(full)==set(units) and len(set(full.values()))==len(full) and all(full[u]==v for u,v in merged.items()) and all(1<=len(v)<=L and set(v)<=set(alphabet) for v in full.values())
        assert r['completion_count']==math.perm(D-len(merged),len(units)-len(merged))
    assert r['no_ordinary_parent_or_language_exclusion'] and r['oracle_not_recovery']
    return not inconsistent
