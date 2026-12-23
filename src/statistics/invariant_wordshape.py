"""Exact forward pushforward to noninitial word lengths, every glyph summed out."""
import math
import numpy as np

def project(tail,K):
    if type(K)is not int or not 3<=K<=64 or not isinstance(tail,str) or tail.startswith(' ') or tail.endswith(' ') or '  'in tail:raise ValueError('Original eligible noninitial record')
    lengths=[len(w) for w in tail.split(' ')]
    validate(lengths,K)
    return dict(lengths=lengths,K=K,observed_words=K-1)

def validate(lengths,K):
    if type(K)is not int or not 3<=K<=64 or not isinstance(lengths,(list,tuple)) or len(lengths)!=K-1 or any(type(n)is not int or n<1 for n in lengths) or sum(lengths)>4096:raise ValueError('Supported positive original noninitial word lengths')

def forward(engine,kernel,lengths,K):
    validate(lengths,K);g=engine.g
    if list(engine.gs)!=kernel['glyphs']:raise ValueError('Original state/glyph order')
    flow=np.zeros((g+2,g));flow[1]=kernel['arrival_mass'];logs=[];steps=0
    def scaled(v):
        nonlocal steps
        mass=float(v.sum())
        if not mass>0 or not math.isfinite(mass):raise ArithmeticError('Positive finite shape mass')
        logs.append(math.log(mass));steps+=1;return v/mass
    flow=scaled(flow) # KEEP this scale; r0 is not a conditional first-word prior.
    for i,L in enumerate(lengths):
        for n in range(L-1):
            new=np.zeros_like(flow);new[2:]=np.einsum('ab,abu->bu',flow,engine.glyph);flow=scaled(new)
        if i+1<len(lengths):
            first=(flow*engine.space).sum(axis=0)@engine.jump;new=np.zeros_like(flow);new[1]=first;flow=scaled(new)
    end=float(np.sum(flow*engine.end))
    if not end>0:raise ArithmeticError('Positive EOS mass')
    logs.append(math.log(end));steps+=1;raw=math.fsum(logs);normal=kernel['word_count_log_probabilities'][K];conditional=raw-normal
    if conditional>1e-8:raise ArithmeticError('Length-record probability aboveone')
    return dict(raw_shape_log_probability=raw,whole_line_count_log_probability=normal,conditional_shape_log_probability=conditional,propagation_steps=steps)
