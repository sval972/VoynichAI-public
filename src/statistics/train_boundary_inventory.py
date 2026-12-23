"""TRAIN diagnostic over unchanged word-unit lists; no source I/O or fitting on holdout."""
from collections import Counter, defaultdict
from fractions import Fraction
from src.statistics.word_inventory_null import (
    permutation_moments, combine_independent_moments, category_score,
    encode_moments, decode_moments, cantelli_reference_bound)
from src.statistics.boundary_information import information_decomposition

NEUTRAL, START, END = 0, 1, 2

def rational(value):
    value = Fraction(value)
    return dict(numerator=str(value.numerator), denominator=str(value.denominator))

def preferences(lines):
    initial, final, symbols = Counter(), Counter(), set()
    for words in lines:
        for word in words:
            if not word or any(not isinstance(u, str) or not u for u in word):
                raise ValueError('Nonempty unit sequences required')
            initial[word[0]] += 1; final[word[-1]] += 1; symbols.update(word)
    return [dict(unit=u, initial=initial[u], final=final[u],
                 classification=START if initial[u] > 2*final[u] else
                 END if final[u] > 2*initial[u] else NEUTRAL)
            for u in sorted(symbols)]

def line_measurement(words, classes):
    if any(not w for w in words): raise ValueError('Empty word')
    cats = [2*int(classes[w[-1]] == END)+int(classes[w[0]] == START) for w in words]
    count = lambda seq: [seq.count(k) for k in range(4)]
    free = permutation_moments(count(cats))
    fixed = permutation_moments(count(cats[1:-1]), (cats[0]//2, cats[-1]%2)) if len(cats)>=2 else free
    return dict(categories=cats, category_counts=count(cats),
                tokens=len(words), boundaries=max(0,len(words)-1), observed=category_score(cats),
                free=encode_moments(free), fixed_edge=encode_moments(fixed))

def summarize(lines):
    observed = sum(r['observed'] for r in lines)
    boundaries = sum(r['boundaries'] for r in lines)
    out = dict(loci=len(lines), tokens=sum(r['tokens'] for r in lines),
               boundaries=boundaries, observed=observed,
               observed_rate=observed/boundaries if boundaries else None)
    for name in ('free', 'fixed_edge'):
        moments = combine_independent_moments([decode_moments(r[name]) for r in lines])
        out[name] = dict(moments=encode_moments(moments),
            reference_rate=float(moments['mean']/boundaries) if boundaries else None,
            signed_excess=rational(observed-moments['mean']),
            upper_reference_bound=rational(cantelli_reference_bound(moments['mean'], moments['variance'], observed, 'upper')),
            lower_reference_bound=rational(cantelli_reference_bound(moments['mean'], moments['variance'], observed, 'lower')),
            zero_variance_lines=sum(decode_moments(r[name])['variance']==0 for r in lines))
    return out

def analyze(projected):
    # Each input record contains one complete original line and its source pointer.
    if not projected: raise ValueError('At least one line required')
    pref = preferences([r['words'] for r in projected])
    classes = {r['unit']:r['classification'] for r in pref}
    lines=[]; pairs=Counter(); groups=defaultdict(list)
    for record in projected:
        row = {k:record[k] for k in ('source_record_index','locus_id','folio_group','page')}
        row.update(line_measurement(record['words'], classes))
        lines.append(row); groups[row['folio_group']].append(row)
        for a,b in zip(record['words'],record['words'][1:]): pairs[a[-1], b[0]]+=1
    ends=sorted({a for a,b in pairs}); starts=sorted({b for a,b in pairs})
    matrix=[[pairs[a,b] for b in starts] for a in ends]
    info=information_decomposition(matrix,[classes[u] for u in ends],[classes[u] for u in starts]) if pairs else None
    return dict(preferences=pref, lines=lines, summary=summarize(lines),
        folios=[dict(folio_group=g, **summarize(rs)) for g,rs in sorted(groups.items())],
        boundary_information=dict(final_units=ends, initial_units=starts,
            counts=matrix, terms=info, finite_train_descriptive_only=True))
