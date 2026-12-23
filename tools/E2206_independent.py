from collections import Counter,defaultdict
from functools import lru_cache
from itertools import accumulate

class Law:
    def __init__(self,texts,alphabet):
        self.alphabet=alphabet
        self.index={c:i for i,c in enumerate(alphabet)}
        self.start=len(alphabet)
        self.total=Counter()
        self.mono=defaultdict(Counter)
        self.tri=defaultdict(Counter)
        for text in texts:
            a=b=self.start
            for char in text:
                c=self.index[char]
                self.total[c]+=1
                self.mono[b][c]+=1
                self.tri[a,b][c]+=1
                a,b=b,c
        self.symbols=sum(self.total.values())
    def export(self):
        return dict(alphabet=self.alphabet,symbols=self.symbols,unigram=[self.total[c] for c in range(self.start)],
            mono=[[b,sorted(n.items())] for b,n in sorted(self.mono.items())],
            tri=[[a,b,sorted(n.items())] for (a,b),n in sorted(self.tri.items())])
    @lru_cache(maxsize=512)
    def row(self,a,b):
        mono,tri=self.mono.get(b,{}),self.tri.get((a,b),{})
        n1,n2=sum(mono.values()),sum(tri.values())
        values=[]
        for c in range(self.start):
            p0=(self.total[c]+1)/(self.symbols+self.start)
            p1=(20*p0+mono.get(c,0))/(n1+20)
            values.append((20*p1+tri.get(c,0))/(n2+20))
        return values
    @lru_cache(maxsize=512)
    def cdf(self,a,b):
        return tuple(accumulate(self.row(a,b)))
    def path(self,text):
        a=b=self.start
        values=[]
        for char in text:
            c=self.index[char]
            values.append(self.row(a,b)[c])
            a,b=b,c
        return values
