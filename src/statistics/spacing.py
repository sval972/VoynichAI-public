"""Explicit uncertain-space policies; preserves the original E002 parser and results."""
from collections import defaultdict
import random
import statistics
from src.corpus.ivtff import BASIC_EVA
from src.statistics.baselines import line_contrasts, percentile

POLICIES=('strict-v1','uncertain-split-v1','uncertain-join-v1')
DERIVED_SPACING_FLAGS={'uncertain_space','not_plain_lowercase_eva','fewer_than_3_strict_tokens'}


def apply_policy(row, policy):
    if policy not in POLICIES:
        raise ValueError(f'Unsupported policy: {policy}')
    if policy=='strict-v1':
        reasons=list(row['line_analysis_exclusions'])
        tokens=list(row['strict_tokens']) if row['strict_tokens'] is not None else None
    else:
        reasons=[x for x in row['line_analysis_exclusions'] if x not in DERIVED_SPACING_FLAGS]
        parts=row['segments']
        boundaries=row['boundaries']
        if len(boundaries)!=len(parts)-1:
            raise ValueError('Malformed segment/boundary representation')
        text=parts[0]
        for boundary,part in zip(boundaries,parts[1:]):
            if boundary not in {'certain','uncertain'}:
                raise ValueError('Unrecognized boundary')
            text+=('.' if boundary=='certain' or policy=='uncertain-split-v1' else '')+part
        if not BASIC_EVA.fullmatch(text):
            reasons.append('not_plain_lowercase_eva')
            tokens=None
        else:
            tokens=text.split('.')
        if tokens is None or len(tokens)<3:
            reasons.append('fewer_than_3_policy_tokens')
    return {**row,'policy':policy,'policy_tokens':tokens,'policy_exclusions':sorted(set(reasons)),
            'policy_eligible':not reasons,'uncertain_boundaries':row['boundaries'].count('uncertain')}


def measurement(row):
    lengths=[len(t) for t in row['policy_tokens']]
    if not row['policy_eligible'] or len(lengths)<3:
        raise ValueError('Measurement requested for ineligible row')
    first,last=line_contrasts(lengths)
    return {'token_count':len(lengths),'first_length':lengths[0],
            'interior_mean_length':sum(lengths[1:-1])/(len(lengths)-2),'last_length':lengths[-1],
            'first_minus_interior':first,'last_minus_interior':last}


def summarize(rows):
    if not rows: return {'loci':0,'folio_groups':0,'pages':0,'tokens':0}
    values=[measurement(r) for r in rows]
    result={'loci':len(rows),'pages':len({r['page'] for r in rows}),
            'folio_groups':len({r['folio_group'] for r in rows}),
            'tokens':sum(v['token_count'] for v in values),
            'loci_with_uncertain_spaces':sum(r['uncertain_boundaries']>0 for r in rows)}
    for key in ['first_length','interior_mean_length','last_length','first_minus_interior','last_minus_interior']:
        result['mean_'+key]=statistics.mean(v[key] for v in values)
    return result


def paired_difference(left,right,replicates=2000,seed=20260923):
    """Left minus right, matched by locus; bootstrap samples clusters with multiplicity."""
    left={r['locus_id']:r for r in left}
    right={r['locus_id']:r for r in right}
    common=sorted(left.keys() & right.keys())
    deltas=[]
    for key in common:
        a,b=left[key],right[key]
        if a['folio_group']!=b['folio_group'] or a['split']!='train' or b['split']!='train':
            raise ValueError('Mismatched group or non-training pair')
        am,bm=measurement(a),measurement(b)
        deltas.append({'locus_id':key,'folio_group':a['folio_group'],
                       'uncertain_boundaries_left':a['uncertain_boundaries'],
                       'uncertain_boundaries_right':b['uncertain_boundaries'],
                       'first_delta':am['first_minus_interior']-bm['first_minus_interior'],
                       'last_delta':am['last_minus_interior']-bm['last_minus_interior']})
    if not deltas:
        return {'loci':0,'folio_groups':0,'endpoints':{}},deltas
    grouped=defaultdict(list)
    for d in deltas: grouped[d['folio_group']].append(d)
    groups=[(len(values),sum(v['first_delta'] for v in values),sum(v['last_delta'] for v in values)) for _,values in sorted(grouped.items())]
    rng=random.Random(seed)
    draws=[[],[]]
    for _ in range(replicates):
        sampled=[rng.choice(groups) for __ in groups]
        n=sum(g[0] for g in sampled)
        for k in range(2): draws[k].append(sum(g[k+1] for g in sampled)/n)
    result={'loci':len(deltas),'folio_groups':len(groups),'bootstrap_replicates':replicates,
            'seed':seed,'direction':'left minus right','endpoints':{}}
    for k,key in enumerate(['first_delta','last_delta']):
        values=[d[key] for d in deltas]
        result['endpoints'][key]={'mean':statistics.mean(values),
            'folio_bootstrap_95_interval':[percentile(draws[k],.025),percentile(draws[k],.975)],
            'per_locus_quantiles':{str(q):percentile(values,q) for q in [0,.025,.25,.5,.75,.975,1]},
            'zero_delta_fraction':sum(abs(v)<1e-12 for v in values)/len(values)}
    return result,deltas
