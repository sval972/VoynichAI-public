"""Prospective independent forward labelled-path reference; not yet executed.

Does not import the reverse producer or its automaton/source-potential routines.
"""
from collections import defaultdict, Counter
from fractions import Fraction as F
from itertools import product


def source_tables(word_counts, alpha):
    alphabet = tuple(sorted(set(''.join(word_counts))))
    counts = defaultdict(Counter)
    for word,n in word_counts.items():
        padded = (None,None,*word,None)
        for i in range(2,len(padded)):
            counts[padded[i-2:i]][padded[i]] += n
    contexts = [(None,None)]+[(None,c) for c in alphabet]+list(product(alphabet,repeat=2))
    table = {}
    for context in contexts:
        total = sum(counts[context].values())+alpha*(len(alphabet)+1)
        for token in (*alphabet,None):
            table[context,token] = (counts[context][token]+alpha)/total
    return alphabet,table


def source_probability(word, table):
    padded = (None,None,*word,None)
    result = F(1)
    for i in range(2,len(padded)):
        result *= table[padded[i-2:i],padded[i]]
    return result


def matched_paths(word, observed, units, bound, rules, epsilon, weights):
    stack = [(0,0,F(1),(),())]
    mass = F(); contexts = defaultdict(F)
    chosen_rules = [F()]*len(rules); background = [F()]*(len(units)*bound)
    literal = F(); complete_paths = 0
    while stack:
        position,offset,p,path_contexts,path_choices = stack.pop()
        if position==len(word):
            if offset==len(observed):
                mass += p; complete_paths += 1
                for ctx in path_contexts:
                    contexts[ctx] += p
                for kind,index in path_choices:
                    if kind=='L':
                        literal += p
                    elif kind=='R':
                        chosen_rules[index] += p
                    else:
                        background[index] += p
            continue
        allowed = min(bound,len(word)-position)
        mask = tuple(index for index,(spelling,unit) in enumerate(rules) if word.startswith(spelling,position))
        ctx = allowed,mask
        den = F(1)+len(units)*allowed*epsilon+sum((weights[index] for index in mask),F())
        if offset<len(observed) and word[position]==observed[offset]:
            stack.append((position+1,offset+1,p/den,path_contexts+(ctx,),path_choices+(('L',0),)))
        for ui,unit in enumerate(units):
            if observed.startswith(unit,offset):
                for k in range(1,allowed+1):
                    stack.append((position+k,offset+len(unit),p*epsilon/den,path_contexts+(ctx,),path_choices+(('B',ui*bound+k-1),)))
        for ri in mask:
            spelling,unit = rules[ri]
            if observed.startswith(unit,offset):
                stack.append((position+len(spelling),offset+len(unit),p*weights[ri]/den,path_contexts+(ctx,),path_choices+(('R',ri),)))
    return dict(mass=mass,contexts=dict(contexts),rules=chosen_rules,background=background,literal=literal,paths=complete_paths)


def evidence(observed, word_counts, alpha, case):
    alphabet,table = source_tables(word_counts,alpha)
    total = F(); contexts = defaultdict(F)
    chosen_rules = [F()]*len(case['rules'])
    background = [F()]*(len(case['units'])*case['bound'])
    literal = F(); lengths = defaultdict(F); word_checks = 0; paths = 0
    for n in range(case['bound']*len(observed)+1):
        for letters in product(alphabet,repeat=n):
            word = ''.join(letters); word_checks += 1
            prior = source_probability(word,table)
            stats = matched_paths(word,observed,case['units'],case['bound'],case['rules'],case['background'],case['weights'])
            paths += stats['paths']; joint = prior*stats['mass']
            total += joint
            if joint:
                lengths[n] += joint
            for key,p in stats['contexts'].items():
                contexts[key] += prior*p
            for i,p in enumerate(stats['rules']):
                chosen_rules[i] += prior*p
            for i,p in enumerate(stats['background']):
                background[i] += prior*p
            literal += prior*stats['literal']
    return dict(evidence=total,supported=bool(total),
                context_counts={key:p/total for key,p in contexts.items()} if total else {},
                chosen_rules=tuple(p/total if total else F() for p in chosen_rules),
                chosen_background=tuple(p/total if total else F() for p in background),
                chosen_literals=literal/total if total else F(),
                length_posterior={n:p/total for n,p in sorted(lengths.items())} if total else {},
                word_checks=word_checks,complete_paths=paths)
