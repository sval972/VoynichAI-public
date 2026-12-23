"""Decisions on anonymous allowable lengths only. No transcription dependencies."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys
from time import process_time

PIN = "af45c734405701301d9299b59b2d7386653ad1d075945897aa4579ae12cad7b9"
INPUT = Path("results/E2408/length_sets/length_sets.json")
OUT = Path("results/preparation/v101_global_length_policy")


def slots(panels, policy):
    demand = Counter()
    for panel in panels:
        demand |= Counter(policy[s] for s in panel if s in policy)
    return demand


def verify(panels, policy, stock):
    assert set(policy) == set().union(*panels)
    assert all(n in s for s, n in policy.items())
    for panel in panels:
        available = list(stock.elements())
        for s in panel:
            available.remove(policy[s])
    for n in stock:
        assert stock[n] == max(sum(policy[s] == n for s in panel) for panel in panels)
    return stock.total()


def search(panels, cap, reverse=False, limit=250000):
    frequency = Counter(s for panel in panels for s in panel)
    order = sorted((s for s in frequency if len(s) > 1), key=lambda s: (-frequency[s], s))
    if reverse:
        order.reverse()
    policy = {s:s[0] for s in frequency if len(s) == 1}
    deadline = process_time() + 12
    visits = 0

    def visit(i):
        nonlocal visits
        visits += 1
        if visits > limit or process_time() > deadline:
            raise TimeoutError
        if reverse:
            # Separate arithmetic for every prefix of the reverse enumeration.
            used = set(policy.values())
            bound = sum(max(sum(policy.get(s) == n for s in p) for p in panels) for n in used)
        else:
            bound = slots(panels, policy).total()
        if bound > cap:
            return None
        if i == len(order):
            return policy.copy()
        s = order[i]
        for n in s:
            policy[s] = n
            answer = visit(i + 1)
            if answer is not None:
                return answer
        del policy[s]
        return None

    try:
        answer = visit(0)
    except TimeoutError:
        return "unresolved", None, visits
    return ("excluded" if answer is None else "feasible"), answer, visits


def fixture():
    a = (1, 2)
    possibilities = [(1,), (2,), a]
    total = 0
    for rows in product(possibilities, repeat=4):
        pp = [rows[:2], rows[2:]]
        sets = sorted(set(rows))
        for cap in (2, 3):
            ok = any(verify(pp, p, slots(pp, p)) <= cap for v in product(*sets)
                     for p in [dict(zip(sets, v))])
            for rev in (False, True):
                assert (search(pp, cap, rev)[0] == "feasible") == ok
            total += 1
    pp = [[a, a], [(1,), (2,)]]
    assert search(pp, 2)[0] == "excluded" and search(pp, 2, limit=0)[0] == "unresolved"
    try:
        verify(pp, {a:1, (1,):1, (2,):2}, Counter({1:1, 2:1}))
    except ValueError:
        pass
    else:
        raise AssertionError("corrupt slot stock admitted")
    return total


def task():
    raw = INPUT.read_bytes()
    assert sha256(raw).hexdigest() == PIN
    with sqlite3.connect(":memory:") as db:
        blob, = db.execute("SELECT json_extract(?, '$.v101')", (raw.decode(),)).fetchone()
    pp = [[tuple(row) for row in p] for p in json.loads(blob)]
    assert sorted(map(len, pp)) == [5,6,8,9,11,13,18,22]
    sets = sorted(set().union(*pp))
    assert all(s and tuple(sorted(set(s))) == s and all(type(n) is int and n > 0 for n in s) for s in sets)
    endpoints = {}
    witness = None
    for name, select in (("shortest", min), ("longest", max)):
        rule = {s:select(s) for s in sets}
        floor = verify(pp, rule, slots(pp, rule))
        endpoints[name] = floor
        if witness is None and floor <= 30:
            witness = rule
    calls = []
    if witness is None:
        decision, witness, count = search(pp, 30)
        calls.append([decision, count])
        if decision == "excluded":
            audit, _, count = search(pp, 30, reverse=True)
            assert audit != "feasible"
            calls.append([audit, count])
            decision = audit
    else:
        decision = "feasible"
    stock = slots(pp, witness) if witness else None
    if witness:
        assert verify(pp, witness, stock) <= 30
    return dict(input_sha256=PIN, endpoints=endpoints, decision=decision, searches=calls,
                distinct_sets=len(sets), policy=[[s,witness[s]] for s in sets] if witness else None,
                witness_stock=stock)


if __name__ == "__main__":
    if sys.argv[1:] == ["fixture"]:
        print(fixture(), "tiny decisions passed")
    else:
        assert not sys.argv[1:]
        from tools.monitored_study_pass import run
        OUT.mkdir(exist_ok=False)
        run(OUT, "policy", task, cpu_cap=40, memory_cap=128*1024**2)
