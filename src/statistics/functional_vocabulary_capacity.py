"""Necessary capacity of a single deterministic word encoder; never sufficient."""
def assess_capacity(plaintext_words, observed_words):
    for name,values in [('plaintext',plaintext_words),('observed',observed_words)]:
        if not isinstance(values,(list,tuple)) or any(type(w) is not str or not w for w in values):
            raise ValueError(name+' must contain literal nonempty strings')
    plaintext=set(plaintext_words);observed=set(observed_words)
    return dict(status='EXCLUDED_FIXED_FUNCTIONAL_VOCABULARY' if len(observed)>len(plaintext) else 'NOT_EXCLUDED_BY_CARDINALITY',plaintext_types=len(plaintext),observed_types=len(observed),type_capacity_deficit=max(0,len(observed)-len(plaintext)),necessary_not_sufficient=True,requires_one_surface_word_per_plaintext_word=True,no_language_exclusion=True)
