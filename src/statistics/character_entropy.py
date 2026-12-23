"""Plugin character entropies with explicit finite-sample conventions."""
from collections import Counter
import math


def entropy(counts):
    total=sum(counts)
    if total<=0: raise ValueError('Entropy needs positive total count')
    if any(c<0 for c in counts): raise ValueError('Negative count')
    return -math.fsum((c/total)*math.log2(c/total) for c in counts if c)


def reference_text(data):
    text=data.decode('utf-8')
    if not text.endswith('\n'): raise ValueError('Expected a terminal line feed')
    text=text[:-1]
    if text.endswith('\r'): text=text[:-1]
    if not text or any(c in text for c in '\r\n\t#\"\''):
        raise ValueError('Outside the audited single-line reader scope')
    return text


def character_profile(text):
    if len(text)<3: raise ValueError('Profile requires at least three codepoints')
    counts=[Counter(text[i:i+n] for i in range(len(text)-n+1)) for n in [1,2,3]]
    h1,h2,h3=[entropy(list(c.values())) for c in counts]
    return {'char.len':len(text),'char.size':len(counts[0]),'char.h0':math.log2(len(counts[0])),
            'char.h1':h1,'char.H2':h2,'char.h2':h2-h1,'char.H3':h3,'char.h3':h3-h2,
            'paired_context_h2':paired_context_entropy(text),
            'ngram_sample_counts':[sum(c.values()) for c in counts]}


def paired_context_entropy(text):
    if len(text)<2: raise ValueError('Need at least one pair')
    pairs=Counter(zip(text[:-1],text[1:]))
    contexts=Counter(text[:-1])
    total=len(text)-1
    return -math.fsum((n/total)*math.log2(n/contexts[a]) for (a,b),n in pairs.items())
