"""Independent ngram-window counts and exact score/certificate verification."""
from fractions import Fraction
from collections import Counter,defaultdict
from tools.E678_independent_supplied import projected
BOS='<BOS>';EOS='<EOS>';UNK='<UNK>'
def expected_model(strings,order,extra):
    alphabet=sorted(set(extra)|{c for s in strings for c in s})+[EOS,UNK];grams=Counter()
    for s in strings:
        seq=[BOS]*order+list(s)+[EOS]
        for i in range(order,len(seq)):grams[tuple(seq[i-order:i+1])]+=1
    rows={}
    for gram,n in grams.items():rows.setdefault(gram[:-1],{})[gram[-1]]=n
    return dict(schema='EXACT_CHARACTER_PRIOR_V1',order=order,pseudocount=[1,10],alphabet=alphabet,bos=BOS,eos=EOS,unk=UNK,training_lines=len(strings),training_characters=sum(len(s) for s in strings),context_counts=[dict(context=list(ctx),outcomes=[[c,n] for c,n in sorted(count.items())],total=sum(count.values())) for ctx,count in sorted(rows.items())],no_probe_or_language_identification_claim=True)
def table(model):return {tuple(r['context']):(dict(r['outcomes']),r['total']) for r in model['context_counts']}
def factor(model,context,c):
    alphabet=model['alphabet'];symbol=c if c in alphabet else UNK;counts,total=table(model).get(tuple(context),({},0));return Fraction(10*counts.get(symbol,0)+1,10*total+len(alphabet))
def advance(model,context,text):
    result=Fraction(1);ctx=tuple(context);order=model['order'];alphabet=set(model['alphabet']);tab=table(model);V=len(alphabet)
    for c in text:
        symbol=c if c in alphabet else UNK;count,total=tab.get(ctx,({},0));result*=Fraction(10*count.get(symbol,0)+1,10*total+V)
        if order:ctx=tuple((list(ctx)+[symbol])[-order:])
    return ctx,result
def score(model,text):
    context,p=advance(model,(BOS,)*model['order'],text);return p*factor(model,context,EOS)
def fraction(record):return Fraction(int(record['numerator']),int(record['denominator']))
def verify_certificate(lattice,model,certificate,best):
    state=lattice['initial_state'];ctx=(BOS,)*model['order'];value=Fraction(1);text='';assert len(certificate['path'])==len(lattice['layers'])
    for layer,step in zip(lattice['layers'],certificate['path'],strict=True):
        arc=layer['arcs'][step['arc_index']];out=projected(arc['output']);assert arc['before']==state and step['position']==layer['position'] and step['projected_output']==out and step['lm_context_before']==list(ctx);after,p=advance(model,ctx,out);assert step['lm_context_after']==list(after) and fraction(step['chunk_factor'])==p;value*=p;text+=out;state=arc['after'];ctx=after
    end=factor(model,ctx,EOS);assert certificate['final_lm_context']==list(ctx) and fraction(certificate['eos_factor'])==end and value*end==best and certificate['projected_string']==text and score(model,text)==best
