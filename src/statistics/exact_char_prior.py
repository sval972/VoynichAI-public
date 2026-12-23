"""Fixed alpha=1/10 character priors with exact rational probabilities."""
from collections import Counter,defaultdict
from fractions import Fraction
BOS='<BOS>';EOS='<EOS>';UNK='<UNK>'

def fit_prior(strings,order,extra_alphabet=()):
    if type(order) is not int or order not in [0,2]:raise ValueError('Fixed order0or2required')
    if not isinstance(strings,list) or any(not isinstance(s,str) for s in strings):raise ValueError('Explicit training strings required')
    extra=set(extra_alphabet)
    if any(not isinstance(c,str) or len(c)!=1 for c in extra):raise ValueError('Single-codepoint source alphabet required')
    alphabet=sorted(extra|{c for s in strings for c in s})+[EOS,UNK];counts=defaultdict(Counter)
    for string in strings:
        context=(BOS,)*order
        for symbol in list(string)+[EOS]:
            counts[context][symbol]+=1
            if order:context=(context+(symbol,))[-order:]
    return dict(schema='EXACT_CHARACTER_PRIOR_V1',order=order,pseudocount=[1,10],alphabet=alphabet,bos=BOS,eos=EOS,unk=UNK,training_lines=len(strings),training_characters=sum(len(s) for s in strings),context_counts=[dict(context=list(context),outcomes=[[c,n] for c,n in sorted(count.items())],total=sum(count.values())) for context,count in sorted(counts.items())],no_probe_or_language_identification_claim=True)

class ExactCharPrior:
    def __init__(self,model):
        if model.get('schema')!='EXACT_CHARACTER_PRIOR_V1' or model.get('pseudocount')!=[1,10] or type(model.get('order')) is not int or model['order'] not in [0,2]:raise ValueError('Declared exact character model required')
        self.order=model['order'];self.alphabet=tuple(model['alphabet']);self.outcomes=set(self.alphabet);self.V=len(self.alphabet);self.counts={};self.totals={};self._chunks={}
        if len(self.outcomes)!=self.V or EOS not in self.outcomes or UNK not in self.outcomes or BOS in self.outcomes:raise ValueError('Distinct outcomes/EOS/UNKrequired')
        for row in model['context_counts']:
            context=tuple(row['context']);count=dict(row['outcomes'])
            if len(context)!=self.order or context in self.counts or len(count)!=len(row['outcomes']) or any(c not in self.outcomes or type(n) is not int or n<=0 for c,n in count.items()) or sum(count.values())!=row['total']:raise ValueError('Invalid or duplicate exact count row')
            self.counts[context]=count;self.totals[context]=row['total']
    def initial(self):return (BOS,)*self.order
    def normalize(self,symbol):return symbol if symbol in self.outcomes else UNK
    def probability(self,context,symbol):
        if len(context)!=self.order:raise ValueError('Exact model context length required')
        symbol=self.normalize(symbol);n=self.counts.get(tuple(context),{}).get(symbol,0);total=self.totals.get(tuple(context),0)
        return Fraction(10*n+1,10*total+self.V)
    def chunk(self,context,text):
        context=tuple(context);key=(context,text)
        if key in self._chunks:return self._chunks[key]
        result=Fraction(1);ctx=context
        for c in text:
            result*=self.probability(ctx,c)
            if self.order:ctx=(ctx+(self.normalize(c),))[-self.order:]
        self._chunks[key]=(ctx,result);return ctx,result
    def score(self,text):
        context,p=self.chunk(self.initial(),text)
        return p*self.probability(context,EOS)

def fraction_record(value):return dict(numerator=str(value.numerator),denominator=str(value.denominator))
def read_fraction(record):return Fraction(int(record['numerator']),int(record['denominator']))
