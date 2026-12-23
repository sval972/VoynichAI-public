"""Source-free normalization, chain-rule and opposed-loss qualifications."""
from hashlib import sha256
from itertools import product
from math import exp, fsum, isfinite, log
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import recall_score_decomposition as model
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel


def flat_prior(probabilities):
    alphabet = tuple('abc'[:len(probabilities)-1]) + (' ',)
    size = len(alphabet)
    p = np.broadcast_to(probabilities, (size+1, size+1, size)).copy()
    empty = np.array([], dtype=np.intp)
    return SimpleNamespace(alphabet=alphabet, index={c:i for i,c in enumerate(alphabet)}, start=size,
        p=p, first_rows=np.broadcast_to(probabilities, (size+1, size)).copy(),
        triple_a=empty, triple_b=empty, triple_c=empty, triple_counts=empty,
        triple_totals=np.zeros((size+1, size+1), dtype=np.int64))


def kernel(prior, stock, history, width, audit=False):
    rows = CounterWordRows(prior) if audit else FactoredWordRows(prior)
    memory = Memory()
    for word, separator in history:
        rows.reset_context()
        rows.observe_word(word)
        memory.observe(word, separator)
    rows.reset_context()
    return ReuseKernel(FactoredVocabularyKernel(rows, compile_stock(stock, prior.alphabet), width, audit),
                       memory, MutationIndex(stock, prior.alphabet, audit), audit)


def main():
    started = time.monotonic()
    prior = FactoredPrior(['abba aa b abb ab ba ']*4, tuple('ab '))
    weights = ([1.,0.,0.], [.6,0.,.4], [.5,.2,.3])
    maximum = 0.
    cases = targets = chains = 0
    for width in range(1,5):
        words = [''.join(chars) for chars in product('ab', repeat=width)]
        for stock in (set(), {words[0]}, set(words[::2]), set(words[:-1])):
            unknown = [word for word in words if word not in stock]
            for history_words in ([], words[:1], words[::2], words):
                history = [(word, True) for word in history_words]
                p = kernel(prior, stock, history, width)
                a = kernel(prior, stock, history, width, True)
                pm, am = model.partition(p), model.partition(a, True)
                assert pm[0] == am[0]
                for part in (1,2):
                    assert np.array_equal(np.isfinite(pm[part]), np.isfinite(am[part]))
                    finite = np.isfinite(pm[part])
                    maximum = max(maximum, float(np.max(abs(pm[part][finite]-am[part][finite]), initial=0)))
                vectors = np.array([p.component_logs(word,0.)-p.fresh.log_unknown+p.fresh.adjusted(0.)[1] for word in unknown])
                for channel in range(3):
                    for seen, logs in ((True,pm[1]), (False,pm[2])):
                        brute = fsum(exp(row[channel]) for word,row in zip(unknown,vectors,strict=True) if (word in pm[0]) == seen)
                        actual = exp(logs[channel]) if isfinite(logs[channel]) else 0.
                        maximum = max(maximum, abs(brute-actual))
                for word in unknown:
                    for mixture in weights:
                        scored = model.score(p,word,mixture,pm)
                        audited = model.score(a,word,mixture,am,7.)
                        maximum = max(maximum,max(abs(x-y) for x,y in zip(scored,audited,strict=True)))
                        assert abs(scored[0]-scored[1]-scored[3]-scored[4]) < 1e-9
                        assert abs(scored[2]-scored[3]-scored[4]) < 1e-9
                        chains += 1
                    targets += 1
                cases += 1
    # Opposed teachers preserve unchanged laws and differ in the losing factor.
    event_kernel = kernel(prior, {'aaa'}, [('a',True)], 1)
    event = model.score(event_kernel,'b',[.5,0.,.5],model.partition(event_kernel))
    assert abs(event[0]+1) < 1e-9 and abs(event[2]) < 1e-9 and event[5] < -.99
    identity_prior = FactoredPrior(['aaaa aaaa aaab ']*100,tuple('ab '))
    identity_kernel = kernel(identity_prior, {'aaaa','aaab'}, [('a',True)]+[('b',True)]*10,1)
    identity = model.score(identity_kernel,'a',[.5,0.,.5],model.partition(identity_kernel))
    assert identity[2] < -.02 and abs(identity[1]) < 1e-9 and identity[5] > .02
    # Positive complements remain finite even when direct subtraction rounds away.
    rare = flat_prior(np.array([.8,.19,1e-14,.01-1e-14]))
    rare_kernel = kernel(rare,set(),[('a',True),('b',True)],1)
    rare_mass = model.partition(rare_kernel)
    assert rare_mass[3]['fresh_positive'] and rare_mass[3]['edit_positive']
    rare_score = model.score(rare_kernel,'c',[.5,.2,.3],rare_mass)
    assert abs(rare_score[4]) < 1e-8
    wide = flat_prior(np.array([1-2e-12,1e-12,1e-12]))
    wide_kernel = kernel(wide,set(),[('a'*512,False)],512)
    wide_mass = model.partition(wide_kernel)
    wide_score = model.score(wide_kernel,'a'*511+'b',[.5,.2,.3],wide_mass)
    assert wide_mass[3]['fresh_positive'] and all(isfinite(value) for value in wide_score)
    memory = Memory()
    memory.observe('a'*512,False)
    assert memory.word_counts(512) == {'a'*512:1}
    memory.observe('b',False)
    assert not memory.word_counts(512)
    assert maximum < 1e-8
    assert model.mixture_mass(np.full(3,-np.inf),[.5,.2,.3]) == -np.inf
    assert model.mixture_mass(np.zeros(3),[.5,.2,.3]) == 0.
    result = dict(status='PASS', actual_input_admissions=0, partitions=cases, targets=targets,
        chain_rules=chains, maximum_delta=maximum, event_teacher=event, identity_teacher=identity,
        rare_complement=rare_score, width512=wide_score, cache_boundary=True,
        target_characters_not_partition_input=True, seconds=time.monotonic()-started,
        code_sha256=sha256((ROOT/'src/statistics/recall_score_decomposition.py').read_bytes()).hexdigest())
    out = ROOT/(sys.argv[1] if len(sys.argv)>1 else 'results/preparation/20261120_recall_decomposition/math_qualification.json')
    out.parent.mkdir(parents=True,exist_ok=True)
    assert not out.exists()
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
