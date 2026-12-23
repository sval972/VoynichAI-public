"""E1124 proper character/SPACE line process with causal valid-space support."""
from math import log,exp,fsum,isfinite
from src.statistics.productive_q_words import StoppedUnits,START,EOS
SPACE=' ';ROLE='LINE'
def render(stream,cuts):
    stream=tuple(stream);cuts=tuple(cuts)
    if not stream or cuts!=tuple(sorted(set(cuts))) or any(not 0<i<len(stream) for i in cuts) or SPACE in stream:raise ValueError('Original nonempty glyphs/ordered cuts required')
    selected=set(cuts);out=[]
    for i,u in enumerate(stream):
        if i in selected:out.append(SPACE)
        out.append(u)
    return tuple(out)
def validate_line(line,glyphs):
    line=tuple(line)
    if not line or line[0]==SPACE or line[-1]==SPACE or not set(line)<=set(glyphs)|{SPACE} or any(a==b==SPACE for a,b in zip(line,line[1:])):
        raise ValueError('Valid nonempty single-SPACE line required')
    return line
def logsum(values):
    values=list(values);m=max(values,default=-float('inf'))
    return m+log(fsum(exp(v-m) for v in values)) if isfinite(m) else m
class ContinuousLine:
    def __init__(self,lines,glyphs):
        self.glyphs=tuple(glyphs)
        if SPACE in self.glyphs:raise ValueError('SPACE is an event separate from glyph alphabet')
        lines=[validate_line(l,self.glyphs) for l in lines]
        if not lines:raise ValueError('Nonempty fitting population required')
        self.lm=StoppedUnits([(l,ROLE) for l in lines],(*self.glyphs,SPACE),forbidden_first=SPACE);self.cache={};self.logcache={}
        units,ps=self.lm.initial(ROLE);self.first=dict(zip(units,ps));self.first_logs={u:log(float(p)) for u,p in self.first.items()}
    def row(self,context):
        context=tuple(context)
        if context not in self.cache:
            raw=dict(zip(self.lm.options,self.lm.row(ROLE,context)));allowed=self.glyphs if context[-1]==SPACE else self.lm.options
            total=sum(raw[u] for u in allowed);self.cache[context]={u:raw[u]/total for u in allowed}
        return self.cache[context]
    def row_logs(self,context):
        context=tuple(context)
        if context not in self.logcache:self.logcache[context]={u:log(float(p)) for u,p in self.row(context).items()}
        return self.logcache[context]
    def log_probability(self,line):
        line=validate_line(line,self.glyphs);context=(START,line[0]);terms=[self.first_logs[line[0]]]
        for u in line[1:]:terms.append(self.row_logs(context)[u]);context=(context[-1],u)
        terms.append(self.row_logs(context)[EOS]);return fsum(terms)
    def predict_mask(self,stream):
        stream=tuple(stream);n=len(stream)
        if not n or not set(stream)<=set(self.glyphs):raise ValueError('Supported nonempty glyph stream required')
        initial=self.first_logs[stream[0]];matrices=[]
        for i in range(1,n):
            matrix=[]
            for previous_cut in (0,1):
                context=(START,stream[i-1]) if i==1 else ((SPACE,stream[i-1]) if previous_cut else stream[i-2:i])
                row=self.row_logs(context);after_space=self.row_logs((stream[i-1],SPACE))
                matrix.append([row[stream[i]],row[SPACE]+after_space[stream[i]]])
            matrices.append(matrix)
        terminal=[self.row_logs((START,stream[-1]) if n==1 else ((SPACE,stream[-1]) if b else stream[-2:]))[EOS] for b in (0,1)]
        forward=[[-float('inf'),initial]]
        for m in matrices:forward.append([logsum(forward[-1][a]+m[a][b] for a in (0,1)) for b in (0,1)])
        z=logsum(forward[-1][b]+terminal[b] for b in (0,1));backward=[None]*n;backward[-1]=terminal[:]
        for i in reversed(range(n-1)):backward[i]=[logsum(matrices[i][a][b]+backward[i+1][b] for b in (0,1)) for a in (0,1)]
        if abs(z-(initial+backward[0][1]))>1e-9 or z>1e-8:raise ArithmeticError('Glyph partition/proper probability failed')
        marginal=[exp(forward[i][1]+backward[i][1]-z) for i in range(1,n)]
        if any(p<0 or p>1+1e-8 for p in marginal):raise ArithmeticError('Invalid cut marginal')
        return dict(initial_log_factor=initial,potentials=matrices,terminal_logs=terminal,log_partition=z,marginals=marginal,expected_words=1+fsum(marginal),
            fixed_initial_state=1,all_masks=True,held_count_input=False)
    def snapshot(self):return dict(glyph_alphabet=self.glyphs,lm=self.lm.snapshot(),first_probabilities={u:str(p) for u,p in self.first.items()},
        raw_EOS_lower_bound=str(self.lm.stopping_lower_bound()),after_SPACE_glyphs_only=True,proper_stop_within_two_steps=True)
