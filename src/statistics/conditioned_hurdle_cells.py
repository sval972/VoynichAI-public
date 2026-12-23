"""Positive conditional draws at fixed edges, fitting class and qualified return.

No input I/O or state observation. Finite cells use exact categorical weights;
unfamiliar/unseen cells use an EOS path with fixed edges and finite exclusions.
"""
from math import fsum,isfinite,log
import numpy as np
from src.statistics.stopped_word_stock import word_log_probability
from src.statistics.vocabulary_tilt import log_sum


def cell_key(law,word):
    u=word not in law.kernel.stock
    return word[0],word[-1],u,word in law.parts(int(u))[0]


def factored_step(rows,previous):
    if not hasattr(rows,'factors'):
        return np.einsum('abc,bc->ab',rows.p[:,:,:rows.glyphs],previous[:,:rows.glyphs])
    fw,tw,pw,page=rows.factors();pa,pb,pc,pn=page
    common=np.einsum('bc,bc->b',rows.law.first_rows[:,:rows.glyphs],previous[:,:rows.glyphs])
    current=fw*common[None,:]
    np.add.at(current,(rows.fit_a,rows.fit_b),tw[rows.fit_a,rows.fit_b]*rows.fit_counts*previous[rows.fit_b,rows.fit_c])
    np.add.at(current,(pa,pb),pw[pa,pb]*pn*previous[pb,pc])
    return current


class EdgeComplementDraw:
    """Raw EOS law at fixed first/last codepoint, excluding finite full words.

    Each forbidden-prefix node sums NONNEGATIVE first-exit alternatives. No
    subtraction of nearly equal masses, probability floors or rejection limit.
    """
    def __init__(self,rows,width,first,last,excluded,audit=False):
        assert 1<=width<=512
        self.rows=rows;self.width=width;self.first=first;self.last=last
        self.forbidden=frozenset(w for w in excluded if len(w)==width and w[0]==first and w[-1]==last)
        p=rows.p;g=rows.glyphs;f=rows.law.index[first];z=rows.law.index[last]
        assert f<g and z<g and np.min(p)>0
        self.prefix=log(float(p[rows.a,rows.b,f]));self.middle=width-2;self.nodes=[]
        if width<=2:
            word=first if width==1 else first+last
            valid=(width!=1 or first==last) and word not in self.forbidden
            self.raw_log_mass=(word_log_probability(rows,word,0.) if valid else -np.inf)
            return
        logs=np.log(p);self.logs=logs
        terminal=logs[:,:,z]+logs[:,z,rows.space][None,:]
        log_h=None
        if not audit:
            current=p[:,:,z]*p[:,z,rows.space][None,:];scale=float(current.max())
            if scale>0 and np.all(current>0):
                current=current/scale;total_scale=log(scale);log_h=[np.log(current)+total_scale]
                for _ in range(self.middle):
                    current=factored_step(rows,current);scale=float(current.max())
                    if scale<=0 or not isfinite(scale) or not np.all(current>0):log_h=None;break
                    current=current/scale;total_scale+=log(scale);log_h.append(np.log(current)+total_scale)
        self.scaled_fallback=log_h is None and not audit
        if log_h is None:
            log_h=[terminal]
            for _ in range(self.middle):
                log_h.append(np.logaddexp.reduce(logs[:,:,:g]+log_h[-1][:,:g][None,:,:],axis=2))
        self.log_h=log_h
        self.nodes=[dict(a=rows.b,b=f,depth=0,children={})]
        for word in sorted(self.forbidden):
            node=0
            for char in word[1:-1]:
                c=rows.law.index[char];parent=self.nodes[node]
                if c not in parent['children']:
                    parent['children'][c]=len(self.nodes)
                    self.nodes.append(dict(a=parent['b'],b=c,depth=parent['depth']+1,children={}))
                node=parent['children'][c]
        self.allowed=[-np.inf]*len(self.nodes)
        if not self.forbidden:
            self.allowed[0]=float(log_h[self.middle][rows.b,f])
        else:
            for i in reversed(range(len(self.nodes))):
                node=self.nodes[i];remaining=self.middle-node['depth']
                if remaining==0:continue
                tail=log_h[remaining-1][node['b'],:g].copy()
                for c,child in node['children'].items():tail[c]=self.allowed[child]
                self.allowed[i]=log_sum(logs[node['a'],node['b'],:g]+tail)
        self.raw_log_mass=self.prefix+self.allowed[0]

    def log_probability(self,word):
        assert isfinite(self.raw_log_mass)
        if len(word)!=self.width or word[0]!=self.first or word[-1]!=self.last or word in self.forbidden:return -np.inf
        return word_log_probability(self.rows,word,0.)-self.raw_log_mass

    def draw(self,rng):
        assert isfinite(self.raw_log_mass),'Empty conditional cell'
        if self.width<=2:return self.first if self.width==1 else self.first+self.last
        rows=self.rows;a,b=rows.b,rows.law.index[self.first];word=[self.first]
        node=0 if self.forbidden else None
        for remaining in range(self.middle,0,-1):
            tail=self.log_h[remaining-1][b,:rows.glyphs].copy()
            if node is not None:
                for c,child in self.nodes[node]['children'].items():tail[c]=self.allowed[child]
            values=self.logs[a,b,:rows.glyphs]+tail;peak=float(values.max());assert isfinite(peak)
            c=rng.choices(rows.letters,weights=np.exp(values-peak),k=1)[0]
            word.append(rows.law.alphabet[c]);a,b=b,c
            node=self.nodes[node]['children'].get(c) if node is not None else None
        word.append(self.last);result=''.join(word)
        assert result not in self.forbidden and len(result)==self.width
        return result


def draw_cell(law,cell,rng,audit=False):
    first,last,unknown,seen=cell;fresh=law.kernel.fresh;pool=law.parts(int(unknown))[0]
    if not unknown:
        assert fresh.group is not None
        candidates=[w for w in fresh.group['words'] if w[0]==first and w[-1]==last and (w in pool)==seen]
    elif seen:
        candidates=[w for w in sorted(pool) if w[0]==first and w[-1]==last]
    else:
        excluded=set(fresh.group['words'] if fresh.group else ())|set(pool)
        draw=EdgeComplementDraw(fresh.rows,fresh.width,first,last,excluded,audit)
        word=draw.draw(rng);assert cell_key(law,word)==cell
        return word
    assert candidates
    logs=[word_log_probability(fresh.rows,w,0.) for w in candidates];peak=max(logs)
    word=rng.choices(candidates,weights=[np.exp(x-peak) for x in logs],k=1)[0]
    assert cell_key(law,word)==cell
    return word
