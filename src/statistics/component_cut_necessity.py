"""Exact labelled paths by number of stored cuts crossed, with non-vacuous cut roles."""
from src.statistics.reading_graph import checked_book

class ComponentCutNecessity:
    def __init__(self,book):
        self.book=checked_book(book);self.max_length=max(map(len,self.book))

    def analyze(self,tokens):
        if not isinstance(tokens,(list,tuple)) or not tokens or len(tokens)>64 or any(not isinstance(t,str) or not t for t in tokens):
            raise ValueError('one to64nonempty literal tokens')
        text=''.join(tokens)
        if len(text)>4096:raise ValueError('derived string exceeds4096codepoints')
        cuts=[];offset=0
        for t in tokens[:-1]:offset+=len(t);cuts.append(offset)
        n=len(text);edges=[[] for _ in range(n+1)]
        for i in range(n):
            for j in range(i+1,min(n,i+self.max_length)+1):
                glyph=text[i:j];labels=self.book.get(glyph)
                if labels:edges[i].append((j,glyph,len(labels),sum(i<c<j for c in cuts)))
        f=[0]*(n+1);b=[0]*(n+1);f[0]=b[n]=1;hist=[{} for _ in range(n+1)];hist[0]={0:1}
        for i in range(n):
            for j,g,k,q in edges[i]:
                f[j]+=f[i]*k
                for d,v in hist[i].items():hist[j][d+q]=hist[j].get(d+q,0)+v*k
        for i in range(n-1,-1,-1):b[i]=sum(k*b[j] for j,g,k,q in edges[i])
        total=f[n];assert total==b[0]==sum(hist[n].values());roles=[]
        for index,c in enumerate(cuts):
            avoiding=f[c]*b[c];crossing=total-avoiding;viable=[dict(start=i,end=j,glyph=g,label_choices=k,labelled_complete_paths_through_edge=f[i]*k*b[j]) for i in range(c) for j,g,k,q in edges[i] if j>c and f[i] and b[j]]
            assert crossing==sum(e['labelled_complete_paths_through_edge'] for e in viable)
            role='NO_COMPLETE_PATH' if total==0 else 'MANDATORY_CROSSING' if avoiding==0 else 'OPTIONAL_CROSSING' if crossing else 'NEVER_CROSSED'
            roles.append(dict(cut_index=index,offset=c,left_token_index=index,right_token_index=index+1,avoiding_paths=avoiding,crossing_paths=crossing,role=role,viable_crossing_edges=viable))
        h={str(k):v for k,v in sorted(hist[n].items())}
        return dict(original_tokens=list(tokens),derived_literal_string=text,recorded_word_cuts=cuts,total_labelled_paths=total,crossing_count_histogram=h,minimum_crossed_cuts=None if not h else min(hist[n]),boundary_respecting_paths=hist[n].get(0,0),cut_roles=roles,scope='fixed book counterfactual cut necessity; no physical unit, probability or translation')
