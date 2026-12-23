from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def combine(records):
    combined={}
    for mapping in records:
        for p,h in mapping.items():
            if not isinstance(p,str) or not isinstance(h,str) or not re.fullmatch('[0-9a-f]{64}',h):raise ValueError('Invalid hash descriptor')
            resolved=(ROOT/p).resolve()
            if not resolved.is_relative_to(ROOT) or '.git' in resolved.relative_to(ROOT).parts:raise ValueError('Outside artifact scope')
            if p in combined and combined[p]!=h:raise ValueError('Conflicting archived expectations: '+p)
            combined[p]=h
    return dict(sorted(combined.items()))
