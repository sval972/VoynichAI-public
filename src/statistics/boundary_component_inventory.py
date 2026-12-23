"""Literal boundary counterfactual; original token arrays remain authoritative."""
from src.statistics.reading_graph import checked_book
class BoundaryComponentInventory:
    def __init__(self,book):
        self.book=checked_book(book);self.max_length=max(map(len,self.book));self.characters=frozenset(''.join(self.book))
    def analyze(self,tokens):
        if not isinstance(tokens,(list,tuple)) or not tokens or len(tokens)>512 or any(not isinstance(t,str) or not t for t in tokens):raise ValueError('bounded nonempty literal token list')
        text=''.join(tokens)
        if len(text)>8192:raise ValueError('bounded derived line')
        cuts=[];end=0
        for t in tokens[:-1]:end+=len(t);cuts.append(end)
        n=len(text);respect=[0]*(n+1);relaxed=[0]*(n+1);respect[0]=relaxed[0]=1;best=[None]*(n+1);best[0]=(0,())
        for i in range(n):
            if not relaxed[i]:continue
            for j in range(i+1,min(n,i+self.max_length)+1):
                glyph=text[i:j];labels=self.book.get(glyph)
                if not labels:continue
                crossing=[c for c in cuts if i<c<j];relaxed[j]+=relaxed[i]*len(labels)
                if not crossing:respect[j]+=respect[i]*len(labels)
                option=(best[i][0]+len(crossing),best[i][1]+((i,j,glyph),))
                if best[j] is None or option<best[j]:best[j]=option
        assert respect[-1]<=relaxed[-1];outside=[dict(index=i,character=c) for i,c in enumerate(text) if c not in self.characters]
        category='ORIGINAL_WORD_BOUNDARIES_SUPPORTED' if respect[-1] else 'SUPPORTED_ONLY_WITH_COMPONENTS_SPANNING_GAPS' if relaxed[-1] else 'UNSUPPORTED_EVEN_WITH_GAP_SPANNING'
        path=None if best[-1] is None else [dict(start=i,end=j,glyph=g,crossed_word_cuts=[c for c in cuts if i<c<j]) for i,j,g in best[-1][1]]
        return dict(original_tokens=list(tokens),derived_gap_ignoring_literal_string=text,recorded_word_cuts=cuts,boundary_respecting_paths=respect[-1],gap_spanning_paths=relaxed[-1],category=category,minimum_recorded_gaps_spanned=None if best[-1] is None else best[-1][0],one_minimum_gap_spanning_glyph_partition=path,outside_character_positions=outside,scope='explicit component-barrier counterfactual, not token repair, translation or historical family adoption')
