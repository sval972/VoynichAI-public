"""Source-free exhaustive persistence and misleading-family challenge."""
from pathlib import Path
from itertools import product
from math import fsum
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.template_state import TemplateState, expert_densities


def families_of_dimension(words, dimension):
    families = []
    # Binary three-site cube, with a fixed first and last sign.
    if dimension == 2:
        for position in range(1, 4):
            for char in 'ab':
                selected = [w for w in words if w[position] == char]
                families.append({w: 1/len(selected) for w in selected})
    else:
        for variable in range(1, 4):
            fixed = [i for i in range(1, 4) if i != variable]
            for chars in product('ab', repeat=2):
                selected = [w for w in words if all(w[i] == c for i, c in zip(fixed, chars))]
                families.append({w: 1/len(selected) for w in selected})
    return families


def main():
    started = time.perf_counter()
    out = ROOT/'results/preparation/20261121_internal_template'
    out.mkdir(parents=True, exist_ok=True)
    words = ['x'+''.join(x)+'z' for x in product('ab', repeat=3)]
    baseline = {w: 1/8 for w in words}
    sequences = list(product(range(8), repeat=4))
    laws, largest = {}, 0.
    alpha = .6  # A planted-control constant, not a native selected parameter.
    for dimension in (1, 2):
        families = families_of_dimension(words, dimension)
        prior = np.full(len(families), 1/len(families))
        cache = {}
        for mode in ('WORD_RESET', 'RECORD', 'PAGE'):
            joint = np.zeros(len(sequences))
            for si, sequence in enumerate(sequences):
                if time.perf_counter()-started > 120:
                    raise RuntimeError('Source-free challenge exceeded 120-second bound')
                state, probability, seen, matrices = TemplateState(prior), 1., set(), []
                for position, index in enumerate(sequence):
                    key = tuple(sorted(seen))
                    if key not in cache:
                        cell = lambda w, s=frozenset(seen): (w[0], w[-1], w in s)
                        order, matrix = expert_densities(baseline, families, cell, alpha)
                        assert order == tuple(words)
                        cache[key] = matrix
                    matrix = cache[key]
                    if mode == 'WORD_RESET' or (mode == 'RECORD' and position % 2 == 0):
                        state.reset()
                    probability *= state.predict(matrix)[index]
                    state.observe(matrix, index)
                    matrices.append(matrix[:, index])
                    seen.add(words[index])
                # Independent sum over fixed latent expert assignments per block.
                if mode == 'PAGE':
                    direct = float(prior @ np.prod(matrices, axis=0))
                elif mode == 'RECORD':
                    direct = float(prior @ (matrices[0]*matrices[1]))*float(prior @ (matrices[2]*matrices[3]))
                else:
                    direct = float(np.prod([prior @ x for x in matrices]))
                largest = max(largest, abs(probability-direct))
                assert abs(probability-direct) < 1e-13
                joint[si] = probability
            assert abs(joint.sum()-1.) < 1e-12 and joint.min() > 0
            name = f'{dimension}_SITE_{mode}'
            laws[name] = joint
            print(name, 'NORMALIZED_AND_LATENT_SUM_PASS', flush=True)
    # Every true law is a planted world. Distinguishability is measured exactly,
    # not inferred from one fortunate random sample or a claim of native power.
    labels = list(laws)
    matrix = np.array([laws[k] for k in labels])
    scores = matrix @ np.log2(matrix).T
    losses = scores.diagonal()[:, None]-scores
    assert losses.min() >= -1e-12
    assert losses.min(axis=1).max() < 1e-12
    off_diagonal = losses[~np.eye(len(labels), dtype=bool)]
    assert off_diagonal.min() > 1e-8, 'At least two proposed planted laws are indistinguishable'
    # Removing the true two-site page family must not turn a wrong law into an
    # adequate explanation. Relative expected score still has a best wrong law.
    true = laws['2_SITE_PAGE']
    retained = [k for k in labels if k != '2_SITE_PAGE']
    distances = {k: float(np.abs(true-laws[k]).sum()/2) for k in retained}
    assert min(distances.values()) > 1e-6
    with (out/'planted_joint_laws.npz').open('xb') as stream:
        np.savez_compressed(stream, **laws)
    receipt = dict(status='PASS', source_role='INVENTED_ONLY', native_source_file_admissions=0,
        independent_latent_sequence_checks=len(sequences)*len(laws),
        worlds=labels, expected_log_score_matrix_bits=scores.tolist(),
        expected_truth_advantages_bits=losses.tolist(),
        smallest_distinct_model_expected_advantage_bits=float(off_diagonal.min()),
        maximum_sequential_vs_latent_sum_difference=largest,
        omitted_true_family_control=dict(status='NONE_EXACT', total_variation=distances),
        initial_single_word_marginals_equal=True,
        fixed_alpha_for_planted_control_only=alpha,
        native_power_or_historical_family_claim=False,
        seconds=time.perf_counter()-started)
    with (out/'planted_challenge.json').open('x',encoding='utf8') as stream:
        json.dump(receipt,stream,indent=2,allow_nan=False);stream.write('\n')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ('expected_log_score_matrix_bits','expected_truth_advantages_bits')}))


if __name__ == '__main__':
    main()
