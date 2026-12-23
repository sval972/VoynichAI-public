# Independent raw-output forward path reference; source spellings unchanged.
from collections import defaultdict
from fractions import Fraction as F

def matched_mapped_paths(word, observed, units, bound, rules, epsilon, weights, literal_map):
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
        if offset<len(observed) and literal_map[word[position]]==observed[offset]:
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
