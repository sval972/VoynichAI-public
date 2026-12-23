"""Identical IID word supply; only overflow versus amount changes line cuts."""
from fractions import Fraction as F
from src.statistics.word_budget_sampling import BudgetCensor
from src.statistics.free_positional_adequacy import position,cohort,compare

MODELS=('AMOUNT_CUT','WORD_WRAP')

def width(fit_records):
    if not fit_records:raise ValueError('Nonempty other-fold fit')
    n=len(fit_records);total=sum(len(r['original_line']) for r in fit_records);w=(total+n-1)//n
    if w<3:raise ValueError('Frozen minimum width')
    return dict(W=w,length_sum=total,fit_lines=n,fit_source_indices=[r['source_index'] for r in fit_records])

def seeds(vi,fold,rep,rank):
    n=114500000+100000000*vi+1000000*fold+10000*rep+10*rank
    return n,n+1

def generate(engine,rng,identities,W,model,ks=None,trace=None,budget=lambda:None):
    if model not in MODELS or not identities or W<3:raise ValueError('Frozen supported configuration')
    trace={} if trace is None else trace;trace.update(proposals=[],kept=[],short=[],terminal_pending=None,rng_before=rng.bit_generator.state);proposals=trace['proposals']
    def draw():
        trace['rng_before_active_word']=rng.bit_generator.state;proposals.append(engine.sample(rng,1))
        if len(proposals)%100==0:budget()
        return len(proposals)-1
    def emit(indices,identity=None):
        line=' '.join(proposals[i]['line'] for i in indices);record=dict(start=indices[0],stop=indices[-1]+1,line=line)
        if identity is None:trace['short'].append(record)
        else:trace['kept'].append(dict(identity=identity,**record))
    if model=='AMOUNT_CUT':
        if ks is None or len(ks)!=len(identities):raise ValueError('Own sampled count vector')
        for identity,k in zip(identities,ks):
            if type(k)!=int or not 3<=k<=256:raise BudgetCensor('sampled_word_cap',k)
            emit([draw() for _ in range(k)],identity)
    else:
        current=[draw()];size=len(proposals[current[0]]['line']);emitted=0
        while True:
            trace['active_line_indices']=current[:];nextword=draw();length=len(proposals[nextword]['line'])
            if size+1+length<=W:
                current.append(nextword);size+=1+length
                if len(current)>256:raise ArithmeticError('Frozen wrap words cap')
            else:
                emitted+=1
                if emitted>10*len(identities)+10:raise ArithmeticError('Frozen emitted line cap')
                emit(current,identities[len(trace['kept'])] if len(current)>=3 else None)
                if len(trace['kept'])==len(identities):trace['terminal_pending']=nextword;break
                current=[nextword];size=length
    trace.pop('active_line_indices',None);trace.pop('rng_before_active_word',None);trace['rng_after']=rng.bit_generator.state;trace['emitted_lines']=len(trace['kept'])+len(trace['short']);return trace

def aggregate(groups):return cohort({g:[position(x) for x in xs] for g,xs in groups.items()})

def decision(configs):
    if len(configs)!=2:raise ValueError('Both views')
    good=True
    for c in configs:
        e=c['WORD_WRAP']['D'];good=good and e['low']<=e['observed']<=e['high'] and abs(e['observed']-e['median'])<=.10 and c['AMOUNT_CUT']['flag']=='UNDER' and e['median']-c['AMOUNT_CUT']['D']['median']>.10
    return 'WORD_WRAP_POSITIONAL_CRITERION_'+('MET' if good else 'NOT_MET')
