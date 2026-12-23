"""Reverse an existing encoder engine for an explicitly closed word-type image.

This is not valid for an arbitrary open plaintext vocabulary or occurrence allocation.
"""
from src.statistics.unit_expansion_dictionary_forward import infer_forward
def infer_wordtype_image(plain_queries,observed_raw_words,*,closed_plain_wordtypes,max_expansion=2):
    if closed_plain_wordtypes is not True:raise ValueError('Explicit closed plaintext-wordtype assumption required; not an open lexicon adapter')
    result=infer_forward(plain_queries,observed_raw_words,max_expansion=max_expansion,max_nodes=1000000,max_word_checks=1000000,max_solutions=256,max_gate_calls=1000000,gate_cache_entries=1000);target=set(observed_raw_words);retained=[];rejected=[]
    for solution in result['solutions']:
        key=dict(solution);image={''.join(key[u] for u in row) for row in plain_queries};(retained if image==target else rejected).append(solution)
    return dict(status=result['status'],backend_result=result,exact_wordtype_image_keys=retained,keys_rejected_only_for_incomplete_observed_type_coverage=rejected,closed_plain_wordtype_assumption=True,word_order_frequency_and_occurrence_allocation_not_inferred=True,observed_atom_boundaries_supplied_but_codeword_boundaries_hidden=True,no_native_language_or_reading_claim=True)
