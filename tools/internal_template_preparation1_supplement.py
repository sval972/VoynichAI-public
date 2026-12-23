"""Output-only planted checks and invented actual-kernel cell-mass pilot."""
from pathlib import Path
from collections import defaultdict
from itertools import product
from hashlib import sha256
from random import Random
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from src.statistics.return_hurdle import HurdleKernel
from src.statistics.hurdle_edge_cells import hurdle_cell_log_mass

OUT = ROOT/'results/preparation/20261121_internal_template'


def write(name, value):
    with (OUT/name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, indent=2, allow_nan=False);stream.write('\n')


def main():
    path = OUT/'planted_joint_laws.npz'
    joint = np.load(path, allow_pickle=False)
    sequences = np.array(list(product(range(8), repeat=4)))
    baseline = np.full(len(sequences), 1/len(sequences))
    marginal_error = 0.
    for label in joint.files:
        values = joint[label]
        assert abs(values.sum()-1.) < 1e-12
        for word in range(8):
            marginal_error = max(marginal_error, abs(values[sequences[:, 0] == word].sum()-1/8))
    assert marginal_error < 1e-12
    # Inherit .02 bits/word from E2232 rather than lowering it to recover weak toys.
    labels = ['2_SITE_WORD_RESET', '2_SITE_RECORD', '2_SITE_PAGE']
    practical = {}
    for truth in labels:
        p = joint[truth]
        comparisons = {label:float(np.dot(p, np.log2(p)-np.log2(joint[label]))/4)
                       for label in labels if label != truth}
        comparisons['BASE'] = float(np.dot(p, np.log2(p)-np.log2(baseline))/4)
        practical[truth] = dict(advantages_bits_word=comparisons,
            decision='TRUE_LAW_ABOVE_MARGIN' if min(comparisons.values()) > .02 else 'OPEN_AT_PRACTICAL_MARGIN')
    assert practical['2_SITE_PAGE']['decision'] == 'TRUE_LAW_ABOVE_MARGIN'
    assert practical['2_SITE_RECORD']['decision'] == 'OPEN_AT_PRACTICAL_MARGIN'
    assert practical['2_SITE_WORD_RESET']['decision'] == 'OPEN_AT_PRACTICAL_MARGIN'
    write('planted_marginal_and_practical_check.json', dict(status='PASS',
        source_sha256=sha256(path.read_bytes()).hexdigest(), native_source_file_admissions=0,
        initial_marginal_maximum_error=marginal_error, practical_margin_bits_word=.02,
        weak_planted_cases_preserved_open=True, practical=practical,
        native_power_claim=False))

    rng = Random(2234001)
    alphabet = tuple('abcdefghijklmnopqrstuvwxyz ')
    pilot = {}
    started = time.perf_counter()
    with (OUT/'edge_pilot_progress.jsonl').open('x',encoding='utf8') as log:
        for shape in ('VARIED_EDGES', 'SHARED_EDGES'):
            def make_word():
                if shape == 'SHARED_EDGES':
                    return 'x'+''.join(rng.choice('abcdefghi') for _ in range(4))+'z'
                return ''.join(rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(6))
            stock = set()
            while len(stock) < 500:
                stock.add(make_word())
            texts = [' '.join(sorted(stock))+' ']
            prior = FactoredPrior(texts, alphabet)
            rows, memory = FactoredWordRows(prior), Memory()
            compiled, index = compile_stock(stock, alphabet), MutationIndex(stock, alphabet)
            query = []
            for i in range(200):
                query.append(sorted(stock)[i] if i % 2 == 0 else make_word())
            event, elapsed, classes = 0, 0., defaultdict(int)
            for i, word in enumerate(query):
                if time.perf_counter()-started > 120:
                    raise RuntimeError('Actual-kernel source-free pilot120second bound')
                fresh = FactoredVocabularyKernel(rows, compiled, len(word))
                kernel = ReuseKernel(fresh, memory, index, include_substitutions=False)
                law = HurdleKernel(kernel, .4, (.7, -.3), (.5, .25, .25))
                point = time.perf_counter()
                value = hurdle_cell_log_mass(law, word)
                elapsed += time.perf_counter()-point
                assert value >= law.log_probability(word)-1e-9 and value <= 1e-8
                classes[str((word not in stock, word in law.parts(int(word not in stock))[0]))] += 1
                rows.observe_word(word);memory.observe(word, True)
                event += 1
                if i % 20 == 0:
                    log.write(json.dumps(dict(shape=shape,queries=event,adapter_seconds=elapsed))+'\n');log.flush()
            pilot[shape] = dict(queries=event, adapter_seconds=elapsed,
                adapter_seconds_per_query=elapsed/event, class_seen_census=dict(classes),
                fitting_types=len(stock), word_width=6, alphabet_letters=26)
            print(shape, json.dumps(pilot[shape]), flush=True)
    write('edge_adapter_pilot.json', dict(status='PASS', native_source_file_admissions=0,
        invented_only=True, cases=pilot, seconds=time.perf_counter()-started,
        not_full_pipeline_cost_certificate=True, no_corpus_or_model_packet_read=True))


if __name__ == '__main__':
    try:
        main()
    except BaseException as error:
        import traceback
        write('supplement_original_failure.json',dict(status='FAILED',type=type(error).__name__,
              error=str(error),traceback=traceback.format_exc(),native_source_file_admissions=0))
        raise
