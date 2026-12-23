"""Nested extension preserving a previously frozen random sample."""
import random

def nested_indices(total,seed,budgets,initial):
 if not budgets or budgets!=sorted(set(budgets)) or min(budgets)<1 or initial not in budgets or max(budgets)>total:
  raise ValueError('Invalid curve dimensions')
 rng=random.Random(seed);base=rng.sample(range(total),initial);seen=set(base)
 remaining=[i for i in range(total) if i not in seen]
 order=base+rng.sample(remaining,max(budgets)-initial)
 return {str(b):sorted(order[:b]) for b in budgets}
