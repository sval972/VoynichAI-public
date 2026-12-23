"""Necessary dictionary feasibility with independent unknown occurrences.

Unknown repeats and unknown/fixed value collisions are deliberately relaxed.
Only a complete negative can prune the original injective shared-key model.
"""
from collections import OrderedDict

class DictionaryRelaxation:
    def __init__(self,vocabulary,max_expansion=16,cache_entries=20000):
        if type(max_expansion) is not int or max_expansion<1:raise ValueError('Positive expansion bound required')
        if type(cache_entries) is not int or cache_entries<0:raise ValueError('Nonnegative cache bound required')
        if any(type(w) is not str or not w for w in vocabulary):raise ValueError('Nonempty literal dictionary strings required')
        self.words=sorted(set(vocabulary));self.wordset=set(self.words);self.maximum=max_expansion;self.cache_entries=cache_entries;self.cache=OrderedDict();self.by_length={}
        for i,w in enumerate(self.words):self.by_length.setdefault(len(w),set()).add(i)
    def _subset(self,kind,literal):
        k=(kind,literal)
        if k in self.cache:self.cache.move_to_end(k);return self.cache[k]
        found={i for i,w in enumerate(self.words) if literal in w} if kind=='contains' else {i for i,w in enumerate(self.words) if w.startswith(literal)} if kind=='prefix' else {i for i,w in enumerate(self.words) if w.endswith(literal)}
        if self.cache_entries:
            self.cache[k]=found
            if len(self.cache)>self.cache_entries:self.cache.popitem(last=False)
        return found
    def check(self,units,fixed):
        if not units or any(type(u) is not int or u<0 for u in units):raise ValueError('Nonempty opaque integer units required')
        if any(type(u) is not int or u<0 or type(v) is not str or not 1<=len(v)<=self.maximum for u,v in fixed.items()):raise ValueError('Typed bounded fixed key required')
        if len(fixed.values())!=len(set(fixed.values())):raise ValueError('Injective partial key required')
        if all(u in fixed for u in units):
            word=''.join(fixed[u] for u in units);possible=word in self.wordset
            return dict(classification='POSSIBLE_RELAXED' if possible else 'IMPOSSIBLE_RELAXED_COMPLETE',dictionary_word_witness=word if possible else None,candidates_tested=1,fully_bound=True,not_global_completion_or_unique=True)
        lo=sum(len(fixed[u]) if u in fixed else 1 for u in units);hi=sum(len(fixed[u]) if u in fixed else self.maximum for u in units)
        candidates=set()
        for length,indices in self.by_length.items():
            if lo<=length<=hi:candidates.update(indices)
        runs=[];run=''
        for u in units:
            if u in fixed:run+=fixed[u]
            elif run:runs.append(run);run=''
        if run:runs.append(run)
        for literal in runs:
            candidates &= self._subset('contains',literal)
            if not candidates:break
        if candidates and units[0] in fixed:
            prefix=''
            for u in units:
                if u not in fixed:break
                prefix+=fixed[u]
            candidates &= self._subset('prefix',prefix)
        if candidates and units[-1] in fixed:
            suffix=''
            for u in reversed(units):
                if u not in fixed:break
                suffix=fixed[u]+suffix
            candidates &= self._subset('suffix',suffix)
        tested=0
        for i in sorted(candidates):
            word=self.words[i];tested+=1;offsets={0}
            for u in units:
                if u in fixed:
                    value=fixed[u];offsets={off+len(value) for off in offsets if word.startswith(value,off)}
                else:offsets={off+n for off in offsets for n in range(1,min(self.maximum,len(word)-off)+1)}
                if not offsets:break
            if len(word) in offsets:return dict(classification='POSSIBLE_RELAXED',dictionary_word_witness=word,candidates_tested=tested,fully_bound=False,not_global_completion_or_unique=True)
        return dict(classification='IMPOSSIBLE_RELAXED_COMPLETE',dictionary_word_witness=None,candidates_tested=tested,fully_bound=False,not_global_completion_or_unique=True)
