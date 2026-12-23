"""Ask if a hidden assignment could change a decision, using separate side margins only."""
from itertools import permutations, product


def can_pairing_change_decision(margins, budget):
    """Return only whether the allowed reassignments have more than one decision."""
    choices = []
    for recto,verso in margins:
        left = tuple(sorted(recto.elements()))
        right = tuple(sorted(verso.elements()))
        if len(left) != len(right) or len(left) > 8:
            raise ValueError("Expected equal, small anonymous side margins")
        # Assign dummy positions in sorted order. Physical leaves never enter.
        choices.append({tuple(sorted(tuple(sorted((a,b))) for a,b in zip(left,order,strict=True)))
                        for order in permutations(right)})

    outcomes = set()
    for assignment in product(*choices):
        pairs = [pair for group in assignment for pair in group]
        signs = sorted({s for pair in pairs for s in pair})
        if not pairs or not 0 <= budget < len(pairs) or len(signs) > 8:
            raise ValueError("Unexpected budget or sign inventory")
        boundaries = set(pair for pair in pairs if pair[0] != pair[1])
        needed = len(pairs) - budget - sum(a==b for a,b in pairs)
        fits = any(sum(tuple(sorted((a,b))) in boundaries for a,b in zip(order,order[1:])) >= needed
                   for order in permutations(signs))
        outcomes.add(fits)
        if len(outcomes) == 2:
            return True
    return False
