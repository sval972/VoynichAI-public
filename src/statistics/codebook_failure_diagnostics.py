"""Literal syntax failures, preserving input units; no edits or translations."""
from src.statistics.reading_graph import checked_book

CATEGORIES=('SUPPORTED','OUTSIDE_CHARACTER_INVENTORY','KNOWN_CHARACTERS_BLOCKED_AT_START','KNOWN_CHARACTERS_DEAD_END')

class CodebookFailureInventory:
    def __init__(self,book):
        self.book=checked_book(book);self.characters=frozenset(''.join(self.book));self.max_length=max(map(len,self.book))

    def classify(self,word):
        if not isinstance(word,str) or len(word)>256:raise ValueError('bounded literal Unicode string')
        n=len(word);forward=[0]*(n+1);forward[0]=1
        for i in range(n):
            if not forward[i]:continue
            for j in range(i+1,min(n,i+self.max_length)+1):
                labels=self.book.get(word[i:j])
                if labels:forward[j]+=forward[i]*len(labels)
        outside=[dict(index=i,character=c) for i,c in enumerate(word) if c not in self.characters];cuts=[i for i,c in enumerate(forward) if c];farthest=max(cuts)
        category='SUPPORTED' if forward[-1] else 'OUTSIDE_CHARACTER_INVENTORY' if outside else 'KNOWN_CHARACTERS_BLOCKED_AT_START' if farthest==0 else 'KNOWN_CHARACTERS_DEAD_END'
        return dict(token=word,paths=forward[-1],supported=forward[-1]>0,category=category,outside_characters=sorted({r['character'] for r in outside}),outside_positions=outside,forward_path_counts=forward,reachable_cuts=cuts,farthest_reachable_cut=farthest,remaining_suffix=word[farthest:],scope='literal fixed-codebook syntax diagnosis only; no repair, glyph equivalence, key, language or translation')
