from collections import Counter
from src.statistics.codebook_failure_diagnostics import CATEGORIES

def aggregate(rows,lookup,model):
    counts=Counter({k:0 for k in CATEGORIES});words=set();failed=set();unknown=Counter()
    for r in rows:
        z=lookup[r['word_id'],model];counts[z['category']]+=1;words.add(r['word_id'])
        if not z['supported']:failed.add(r['word_id'])
        for c in z['outside_characters']:unknown[c]+=1
    return dict(occurrences=len(rows),types=len(words),failed_types=len(failed),category_counts=dict(counts),unknown_character_token_occurrences=dict(sorted(unknown.items())))
