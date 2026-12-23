"""New predefined uncertain population; old count-density grid never evaluated."""
from src.statistics import uncertain_line_counts as old
from src.statistics import local_composition_position as pos
POLICIES=old.POLICIES

def project(packet,scope,split,audit=False):
    validated=old.project(packet,scope,split,audit);originals={r['locus']:r for r in packet['selected']}
    for policy in POLICIES:
        for row in validated['rows'][policy]:
            tokens=originals[row['locus']]['policies'][policy]['tokens']
            assert all(not any(c.isspace() for c in w) for w in tokens)
            if audit:
                characters=[]
                for i,w in enumerate(tokens):
                    if i:characters.append(' ')
                    characters.extend(w)
                line=''.join(characters)
            else:line=' '.join(tokens)
            assert len(pos.words(line))==row['K'] and len(line)<=4096
            row['line']=line;row['glyphs']=sum(map(len,tokens))
    for a,b in zip(*(validated['rows'][p] for p in POLICIES)):
        assert a['locus']==b['locus'] and a['line'].replace(' ','')==b['line'].replace(' ','')
    return validated

def decision(configs):
    assert [r['policy'] for r in configs]==list(POLICIES)
    for d in ('UNDER','OVER'):
        if all(r['flag']==d for r in configs):return 'GAP_POLICY_ROBUST_POSITION_MISMATCH_'+d
    return 'NO_ROBUST_BOTH_POLICY_POSITION_MISMATCH'

def seed(policy_index,fold,rep):
    assert policy_index in (0,1) and 0<=fold<5 and 0<=rep<39
    return 1168000+1000000*policy_index+1000*fold+rep
