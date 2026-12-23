"""Scope guard and binary-q scoring for proposed derived-VAL transport."""
from fractions import Fraction as F
from src.statistics.unseen_base_transfer import canonical,classify

def require_scope(preparation,code_sha,fit_sha,approval):
    if not isinstance(approval,dict) or approval.get('status')!='APPROVED_BY_HUMAN':
        raise PermissionError('New derived-VAL scope requires explicit human approval')
    wanted=dict(protocol_sha256=preparation['protocol_sha256'],code_freeze_sha256=code_sha,
                train_fit_freeze_sha256=fit_sha,groups=preparation['groups'],pages=preparation['pages'])
    if any(approval.get(k)!=v for k,v in wanted.items()) or not approval.get('human_instruction','').strip():
        raise PermissionError('Approval does not bind this exact protocol/code/TRAIN-fit/page scope')
    return True

def score_derived(event,model,raw_prior,word_vocab,base_vocab,scope):
    if (event.get('analysis_role')!='validation' or event['group'] not in scope['groups'] or
        event['page'] not in scope['pages'] or event['role'] not in ('SECOND','INTERIOR','LAST')):
        raise ValueError('Unadmitted validation event')
    if type(event['q']) is not bool or type(event['y']) is not bool:raise ValueError('Nonboolean original endpoint flag')
    q,y=model['q_unit'],model['y_unit'];base=tuple(event['base'])
    if bool(event['excluded'])!=(not base):raise ValueError('Original empty-base exclusion mismatch')
    word=((q,)+base) if event['q'] else base
    if not word:raise ValueError('Empty original target word')
    category,b=classify(word,q,word_vocab,base_vocab)
    mass=raw_prior.first_mass(event['role']);counts=next((r['counts'] for r in model['rawqy'] if r['role']==event['role'] and r['b']==event['y']),{})
    adjusted=(int(counts.get('1',0))+20*mass)/(sum(counts.values())+20)
    raw=raw_prior.probability(word,event['role']);factor=adjusted/mass if event['q'] else (1-adjusted)/(1-mass)
    return dict(**event,word=word,canonical_base=b,novelty=category,
        previous_end=y if event['y'] else None,previous_end_binary_only=True,
        p=dict(RAW=str(raw),RAW_QY=str(raw*factor)),binary_factor=str(factor))
