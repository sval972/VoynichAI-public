"""Same-gathering opportunities in the published E2448 counts, no reassignment."""
import sys,json
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_pairs as pp

RULES={'H':(0,()), 'L':(1,()), 'I':(2,()), 'HLI':(slice(None),()),
       'H_given_I':(0,(2,)), 'H_given_L':(0,(1,)), 'H_given_LI':(0,(1,2))}


def match(a,b,rule):
    i,hold=RULES[rule]
    return a[i]!=b[i] and all(a[j]==b[j] for j in hold)


def opportunities(bank,scope,rule,preserve=False):
    # Count available settings, never substitute a category. Preserve applies
    # independently to each endpoint's source of potential alternatives.
    result=Counter()
    split=('train','validation') if scope=='all' else (scope,)
    blocks=defaultdict(list)
    for k in bank[scope]:
        blocks[pp.group(k)].append(k)
    for keys in blocks.values():
        holders={s: sum((bank[s].get(k,Counter()) for k in keys),Counter()) for s in split}
        allc=sum(holders.values(),Counter())
        i,_=RULES[rule]
        values={p[i] for p in allc}
        one_level=len(values)==1
        local=any(match(p,q,rule) for p in allc for q in allc)
        result['gatherings']+=1
        result['single_level']+=one_level
        result['any_other_sheet_setting']+=len(keys)>1
        result['local_any']+=local
        # Simultaneous variation within the focal source is a separate condition.
        for key in keys:
            c=bank[scope][key]
            n=c.total()
            pairs=comb(n,2)
            possible=Counter()
            for s in split:
                own=bank[s].get(key,Counter())
                outside=holders[s]-own if preserve else allc-c
                for p,v in own.items():
                    if any(match(p,q,rule) for q in outside):
                        possible[p]+=v
            m=possible.total()
            reason=('single_sheet' if len(keys)==1 else 'one_level' if one_level else
                    'no_match' if not m else 'some')
            for desc,flag in [('total',True),('mixed_setting',local), (reason,True)]:
                if flag:
                    result[desc+'_sheets']+=1
                    result[desc+'_repeated']+=n>=2
                    result[desc+'_pairs']+=pairs
                    result[desc+'_panels']+=n
            # If split is preserved an alternative must occur in that endpoint's
            # split. This does not assert an exchange or require a common donor.
            result['both_pairs']+=comb(m,2)
            result['either_pairs']+=pairs-comb(n-m,2)
            result['both_sheets']+=m>=2
            result['eligible_panels']+=m
            result['unconditional_gathering_variation']+=not one_level
    return result


def tables(bank):
    return {s:{k:opportunities(bank,'all' if s=='preserve' else s,k,s=='preserve') for k in RULES}
            for s in (*pp.pc.SCOPES,'preserve')}


if __name__=='__main__':
    print(json.dumps(tables(pp.read()),indent=2,sort_keys=True))
