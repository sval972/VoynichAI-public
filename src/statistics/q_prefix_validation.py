"""Proposed E1111 validation-role collection; unchanged E1109 feature definition."""
from collections import Counter,defaultdict
from src.statistics.conditional_layout import distribution

CELLS=('interior_r','interior_m','last_r','last_m')

def require_authorization(preparation,freeze_sha256,authorization):
    if not isinstance(authorization,dict) or authorization.get('status')!='APPROVED_BY_HUMAN':
        raise PermissionError('Protected-data scope has no explicit human approval')
    expected=preparation['bindings']['experiments/PROPOSED_Q_PREFIX_VAL_TRANSPORT.md']
    if (authorization.get('protocol_sha256')!=expected or authorization.get('code_freeze_sha256')!=freeze_sha256 or
        authorization.get('groups')!=preparation['groups'] or authorization.get('pages')!=preparation['pages'] or
        not authorization.get('human_instruction','').strip()):
        raise PermissionError('Approval does not match the frozen protocol/code/page scope')
    return True

def collect_validation(lines,representation):
    if representation not in ('EVA','STA'):
        raise ValueError(representation)
    q,y=('q','y') if representation=='EVA' else ('D1','A2')
    cells=defaultdict(Counter);groups={};ledger=[]
    for source_index,row in lines:
        if row['split']!='validation':
            raise ValueError('Validation role required, no role reassignment')
        words=[tuple(w) for w in (row['tokens'] if representation=='EVA' else row['units'])]
        if len(words)<3 or any(not w for w in words):
            raise ValueError('Invalid eligible validation line')
        for i in range(1,len(words)):
            prefix=words[i][0]==q;base=words[i][1:] if prefix else words[i]
            role='SECOND' if i==1 else ('LAST' if i==len(words)-1 else 'INTERIOR')
            event=dict(source_index=source_index,locus=row['locus_id'],index=i,page=row['page'],group=row['folio_group'],
                       base=base,role=role,q=prefix,y=words[i-1][-1]==y,excluded=not base,analysis_role='validation')
            ledger.append(event)
            if not base:
                continue
            if base[-1]!=words[i][-1]:
                raise ValueError('Ending changed under stripping')
            context=row['page'],base,role;groups[context]=row['folio_group']
            cell=('last_' if event['y'] else 'interior_')+('m' if prefix else 'r')
            cells[context][cell]+=1
    result=[]
    for context,counts in sorted(cells.items()):
        table={k:counts[k] for k in CELLS}
        _,weights,_,_=distribution(table)
        result.append(dict(context=context,group=groups[context],counts=table,n=sum(table.values()),variable=len(weights)>1))
    return result,ledger
