"""Finite observed-stock closure with one-edit or two-fragment productions."""

from collections import defaultdict


def index_fragments(forms):
    keys,donors,recipes = defaultdict(set),defaultdict(set),defaultdict(list)
    for rep,words in sorted(forms.items()):
        for word,units in sorted(words.items()):
            for cut in range(2,len(units)-1):
                left = rep,len(units),cut,'LEFT',units[:cut]
                right = rep,len(units),cut,'RIGHT',units[cut:]
                keys[word].update((left,right))
                donors[left].add(word)
                donors[right].add(word)
                recipes[word].append((left,right))
    return keys,donors,recipes


def fixed_point(stock,candidates,neighbors,index,allow_splice,audit,budget):
    keys,donors,recipes = index
    reached = set(stock)
    waiting = set(candidates)-reached
    if audit:
        while waiting:
            budget()
            added = {w for w in waiting if neighbors[w] & reached or
                     (allow_splice and any(donors[a] & reached and donors[b] & reached
                                           for a,b in recipes.get(w,())))}
            if not added:
                break
            reached.update(added)
            waiting -= added
    else:
        available = set().union(*(keys[w] for w in reached if w in keys)) if allow_splice else set()
        while waiting:
            budget()
            added = {w for w in waiting if neighbors[w] & reached or
                     (allow_splice and any(a in available and b in available for a,b in recipes.get(w,())))}
            if not added:
                break
            reached.update(added)
            waiting -= added
            if allow_splice:
                for w in added:
                    available.update(keys.get(w,()))
    return reached


def one_seed(stock,candidates,targets,neighbors,index,allow_splice,audit,budget):
    base = fixed_point(stock,candidates,neighbors,index,allow_splice,audit,budget)
    unresolved = targets-base
    if not unresolved:
        return set(),{}
    attempts = {}
    for w in sorted(candidates-base):
        budget()
        reached = fixed_point(base | {w},candidates,neighbors,index,allow_splice,audit,budget)
        attempts[w] = unresolved-reached
    return unresolved,attempts
