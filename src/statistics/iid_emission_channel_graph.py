"""Exact reading graph for a supplied IID emission surrogate."""
from fractions import Fraction as F
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
from src.statistics.context_reading_graph import value

class IIDEmissionChannelGraph(SparseTrigramChannelGraph):
    def __init__(self,book,start,transition,rate,trigrams=None,q=F(17,36),enabled=True,emissions=None,emission_enabled=True):
        super().__init__(book,start,transition,rate,trigrams,q,enabled)
        if type(emission_enabled)is not bool:raise ValueError('literal emission flag')
        expected={(g,p) for g,values in self.reader.book.items() for p in values}
        if not isinstance(emissions,dict) or set(emissions)!=expected:raise ValueError('complete book emission probabilities')
        self.emissions={k:value(v) for k,v in emissions.items()}
        for plain in {p for g,p in expected}:
            if sum(v for (g,p),v in self.emissions.items() if p==plain)!=1:raise ValueError('each component emission row normalized')
        self.emission_enabled=emission_enabled
    def edges(self,tokens):
        edges,n=super().edges(tokens)
        if not self.emission_enabled:return edges,n
        offset=0
        for text in tokens:
            end=offset+len(text)
            for local in range(len(text)):
                i=offset+local
                edges[i]=[(dest,p,ch*self.emissions[text[local:dest-offset],p]) for dest,p,ch in edges[i]]
            offset=end+1
        return edges,n
    def parse(self,tokens):
        r=super().parse(tokens)
        r['score_scope']='IID rejection-conditioned emission surrogate with ideal component/separator score; not finite-deck likelihood or combined-stream mode'
        return r
