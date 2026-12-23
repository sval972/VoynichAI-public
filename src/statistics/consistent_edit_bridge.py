"""One literal bridge with deterministic representations in two conventions."""

from collections import defaultdict
from string import ascii_lowercase

from src.statistics import edit_bridge_contact as contact


def candidates(indexes,targets,decoders,code_alphabets,budget=lambda:None):
    words = set()
    for seq,groups in indexes[0].observed.items():
        if not targets.isdisjoint(groups):
            budget()
            words.update(contact.edits(seq,tuple(ascii_lowercase)+(contact.UNSEEN,)))
    for index,decode,alphabet in zip(indexes[1:],decoders,code_alphabets,strict=True):
        for seq,groups in index.observed.items():
            if not targets.isdisjoint(groups):
                budget()
                words.update(tuple(decode(code)) for code in contact.edits(seq,alphabet))
    return sorted(words-indexes[0].observed.keys())


def channel_contacts(literal,indexes,encode):
    links = [indexes[0].neighbors(literal)]
    for i,index in enumerate(indexes[1:]):
        units = None if contact.UNSEEN in literal else encode(''.join(literal),i)
        links.append(index.neighbors(units) if units is not None else set())
    return links


def solve(indexes,targets,grounded,decoders,alphabets,encode,budget=lambda:None):
    targets = set(targets)
    possibilities = candidates(indexes,targets,decoders,alphabets,budget)
    best = dict(remaining=len(targets),word=None,hit=[],grounded=False,channel_components=[[],[],[]])
    counts = defaultdict(int)
    for literal in possibilities:
        budget()
        contacts = channel_contacts(literal,indexes,encode)
        touched = set().union(*contacts)
        hit = targets & touched
        if not hit:
            counts['no_corroborated_contact'] += 1
            continue
        counts['contacts_corroborated_component'] += 1
        rooted = not grounded.isdisjoint(touched)
        remains = len(targets)-len(hit)+int(not rooted)
        if remains<best['remaining']:
            best = dict(remaining=remains,word=list(literal),hit=sorted(hit),grounded=rooted,
                        channel_components=[sorted(x) for x in contacts])
    assert len(possibilities)==sum(counts.values())
    return best | dict(candidates=len(possibilities),candidate_dispositions=dict(counts))
