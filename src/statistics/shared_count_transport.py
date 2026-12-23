"""Frozen fivefold count-only ensemble; prefix metadata projection and scope gate."""
import re,math
from fractions import Fraction as F
from collections import defaultdict
import numpy as np
from src.statistics.shared_word_extent import nb_log
PREFIX=re.compile(rb'^\{"source_index":([0-9]+),"locus":"([A-Za-z0-9_.]{1,128})","index":([0-9]+),"page":"([A-Za-z0-9_]{1,64})","group":"([A-Za-z0-9_]{1,64})","base":')
VIEWS=('ZL_EVA','IT_EVA')
def metadata_prefix(line):
    if not isinstance(line,bytes) or len(line)>1048576:raise ValueError('Bounded binary occurrence record required')
    m=PREFIX.match(line[:512])
    if m is None:raise ValueError('Noncanonical five-field metadata prefix; no body parse')
    source,locus,index,page,group=m.groups();result=dict(source_index=int(source),locus=locus.decode('ascii'),index=int(index),page=page.decode('ascii'),group=group.decode('ascii'))
    if result['index']<1 or result['index']>511 or result['locus'].split('.',1)[0]!=result['page']:raise ValueError('Invalid original noninitial occurrence identity')
    return result
def project(lines,scope,split):
    result=[];current=None;seen_index=set();seen_locus=set();next_index=1;start=0;metadata=None;n=0
    def finish(end):
        if current is None:return
        if next_index<3:raise ValueError('Original eligible line must have >=3 words')
        result.append(dict(**metadata,word_count=next_index,original_derived_start=start,original_derived_end_exclusive=end,analysis_role='validation'))
    for number,line in enumerate(lines):
        e=metadata_prefix(line);n=number+1
        if e['group'] not in scope['groups'] or e['page'] not in scope['pages'] or split[e['group']]['split']!='validation' or e['page'] not in split[e['group']]['pages']:raise ValueError('Outside exact derived-VAL count scope')
        key=(e['source_index'],e['locus'])
        if key!=current:
            finish(number)
            if e['source_index'] in seen_index or e['locus'] in seen_locus:raise ValueError('Repeated/noncontiguous original line identity')
            seen_index.add(e['source_index']);seen_locus.add(e['locus']);current=key;next_index=1;start=number;metadata={k:e[k] for k in ('source_index','locus','page','group')}
        if any(e[k]!=v for k,v in metadata.items()) or e['index']!=next_index:raise ValueError('Duplicate/gap/inconsistent original index sequence')
        next_index+=1
    finish(n)
    return sorted(result,key=lambda r:(r['source_index'],r['locus']))
def require_scope(prep,code_sha,train_sha,approval):
    if not isinstance(approval,dict) or approval.get('status')!='APPROVED_BY_HUMAN':raise PermissionError('Missing new exact count-only derived-VAL authorization')
    wanted=dict(protocol_sha256=prep['protocol_sha256'],code_freeze_sha256=code_sha,train_freeze_sha256=train_sha,groups=prep['groups'],pages=prep['pages'],sources=prep['sources'],projection='five-metadata-fields-counts-only',producer_passes_per_file=1,auditor_passes_per_file=1)
    if any(approval.get(k)!=v for k,v in wanted.items()) or not approval.get('human_instruction','').strip():raise PermissionError('Approval does not match frozen count projection/code/TRAIN/source scope')
    return True
def logmean(values):
    m=max(values);return m+math.log(math.fsum(math.exp(v-m) for v in values))-math.log(len(values))
def evaluate(counts,mus):
    if len(mus)!=5 or not counts or any(type(k)!=int or k<3 for k in counts):raise ValueError('Five frozen means and original eligible word counts')
    folds=[];xs=[k-3 for k in counts]
    for fold,mu in enumerate(mus):
        mu=F(mu)
        if mu<=0:raise ValueError('Positive unchanged TRAINmeans')
        beta=2/mu;ind=math.fsum(nb_log(x,2,beta) for x in xs);s=0;shared=[]
        for n,x in enumerate(xs):shared.append(nb_log(x,2+s,beta+n));s+=x
        folds.append(dict(fold=fold,mu=str(mu),independent_log_probability=ind,shared_log_probability=math.fsum(shared)))
    ind=logmean([r['independent_log_probability'] for r in folds]);shared=logmean([r['shared_log_probability'] for r in folds]);gain=(shared-ind)/math.log(2)
    if len(counts)==1 and gain!=0:raise ArithmeticError('Exact singleton marginal identity failed')
    return dict(n=len(counts),word_total=sum(counts),excess_total=sum(xs),folds=folds,independent_log_probability=ind,shared_log_probability=shared,gain_bits=gain,gain_bits_per_line=gain/len(counts))
def readiness(rows,groups):
    counts={g:sum(r['group']==g for r in rows) for g in groups};return dict(lines=len(rows),nonempty_groups=sum(n>0 for n in counts.values()),multiline_groups=sum(n>=2 for n in counts.values()),group_lines=counts,ready=len(rows)>=100 and sum(n>0 for n in counts.values())>=10 and sum(n>=2 for n in counts.values())>=10)
def summarize(groups,seed):
    if not groups:raise ValueError('Nonempty scoredgroups')
    values=np.array([r['score']['gain_bits_per_line'] for r in groups]);rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(groups),size=(2000,len(groups)));draws=values[indices].mean(axis=1)
    mean=float(values.mean());low=float(np.quantile(draws,.025));high=float(np.quantile(draws,.975))
    return dict(mean=mean,low=low,high=high,pooled=math.fsum(r['score']['gain_bits'] for r in groups)/sum(r['score']['n'] for r in groups),negative_groups=int(np.sum(values<0)),zero_groups=int(np.sum(values==0)),indices=indices.tolist(),draws=draws.tolist(),passed=mean>.05 and low>0)
