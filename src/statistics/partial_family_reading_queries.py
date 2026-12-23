"""Existential reading constraints under a supplied, qualified family cover.

Positive extensions are witnesses. Negative answers require complete coverage
and complete local searches. Marginal possibilities are not a joint message.
"""
import math
from src.statistics.unit_expansion_crib import solve_cribs


def reading_query(family_result, unit_inventory, atom_alphabet, queries,
                  max_codeword_length=2, max_local_nodes=10000,
                  max_local_solutions=256, max_family_calls=256):
    if (not isinstance(unit_inventory, (list, tuple)) or not unit_inventory
            or len(unit_inventory) > 64 or len(set(unit_inventory)) != len(unit_inventory)
            or any(type(u) is not int or u < 0 for u in unit_inventory)):
        raise ValueError('Distinct supplied nonnegative units required')
    if (not isinstance(atom_alphabet, (list, tuple)) or not atom_alphabet
            or len(set(atom_alphabet)) != len(atom_alphabet)
            or any(type(c) is not str or len(c) != 1 for c in atom_alphabet)):
        raise ValueError('Distinct one-codepoint observed atoms required')
    if (type(max_codeword_length) is not int or not 1 <= max_codeword_length <= 8
            or any(type(v) is not int or v < 1 for v in
                   [max_local_nodes, max_local_solutions, max_family_calls])):
        raise ValueError('Positive bounded controls required')
    allowed = set(unit_inventory)
    alphabet = set(atom_alphabet)
    domain = sum(len(alphabet) ** n for n in range(1, max_codeword_length + 1))
    if domain > 4096:
        raise ValueError('Domain exceeds qualified bound')
    if family_result.get('status') not in ['COMPLETE', 'CENSORED']:
        raise ValueError('Qualified family-cover status required')
    words = family_result['plaintext_wordtypes']
    raws = family_result['observed_wordtypes']
    if (any(not w or len(w) > 128 or any(type(u) is not int or u not in allowed for u in w)
            for w in words) or any(type(r) is not str or not r or len(r) > 128
                                  or any(c not in alphabet for c in r) for r in raws)):
        raise ValueError('Literal family lexicon and raw types required')
    if (not isinstance(queries, (list, tuple)) or len(queries) > 128
            or any(not isinstance(q, (list, tuple)) or len(q) != 2
                   or list(q[0]) not in words or q[1] not in raws for q in queries)):
        raise ValueError('Queries must use existing lexical words and raw types')
    if (family_result['codeword_domain_size'] != domain
            or family_result['total_prior_full_key_space'] !=
            (math.perm(domain, len(allowed)) if domain >= len(allowed) else 0)):
        raise ValueError('Family cover domain mismatch')
    # Coverage completeness is a provenance assertion from the qualified producer;
    # this query engine validates soundness, not completeness of an arbitrary cover.
    families = []
    for f in family_result['families']:
        k = dict(f['bindings'])
        if (len(k) != len(f['bindings']) or not set(k) <= allowed
                or len(set(k.values())) != len(k)
                or any(type(v) is not str or not 1 <= len(v) <= max_codeword_length
                       or any(c not in alphabet for c in v) for v in k.values())
                or domain < len(allowed)):
            raise ValueError('Invalid family binding or completion capacity')
        if not all(any(set(w) <= set(k) and ''.join(k[u] for u in w) == r
                       for w in words) for r in raws):
            raise ValueError('Family lacks fully bound observation witnesses')
        families.append(k)
    incomplete = family_result['status'] != 'COMPLETE'
    diagnostics = []
    witness = None
    calls = 0
    for index, k in enumerate(families):
        if calls >= max_family_calls:
            incomplete = True
            break
        seeds = sorted(k)
        encoded = [[u] for u in seeds] + [list(w) for w, r in queries]
        texts = [k[u] for u in seeds] + [r for w, r in queries]
        calls += 1
        if not encoded:
            result = dict(status='COMPLETE', nodes=0, solutions=[[]])
        else:
            result = solve_cribs(encoded, texts, max_expansion=max_codeword_length,
                                 max_nodes=max_local_nodes,
                                 max_solutions=max_local_solutions)
        diagnostics.append(dict(family_index=index, result=result))
        if result['status'] != 'COMPLETE':
            incomplete = True
        if result['solutions']:
            extension = dict(result['solutions'][0])
            assert all(extension[u] == v for u, v in k.items())
            assert set(extension) <= allowed and len(set(extension.values())) == len(extension)
            assert all(''.join(extension[u] for u in w) == r for w, r in queries)
            witness = dict(family_index=index, bindings=result['solutions'][0],
                           unassigned_units=[u for u in unit_inventory if u not in extension],
                           full_completion_count=math.perm(domain-len(extension),
                                                          len(allowed)-len(extension)))
            break  # Existence is proved; this is not enumeration of all witnesses.
    status = 'POSSIBLE' if witness is not None else ('UNKNOWN_CENSORED' if incomplete else 'IMPOSSIBLE')
    return dict(status=status, witness=witness, local_diagnostics=diagnostics,
                local_calls=calls, local_nodes=sum(x['result']['nodes'] for x in diagnostics),
                incomplete_cover_or_local_search=incomplete,
                negative_requires_complete_qualified_cover=True,
                possibility_not_translation=True, joint_shared_key_required=True)
