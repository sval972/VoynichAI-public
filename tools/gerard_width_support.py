"""Design reference for a test based on explicit statements of blade width in Gerard."""
from fractions import Fraction
from math import comb

from tools.herbal_leaf_opportunity import LEAF, WIDTH, candidates

# The judgments refer only to the text. Images are deliberately absent.
COMPARATIVE_ONLY = {705, 1403, 1534}
OPPOSITE_BLADE_POSITIONS = {1187}


def direct_descriptions():
    groups = {kind: [] for kind in WIDTH}
    for page in candidates(include_passages=True):
        words = page["description_words"][:44]
        leaves = [i for i, word in enumerate(words) if LEAF.fullmatch(word)]
        for kind, pattern in WIDTH.items():
            hits = [j for j, word in enumerate(words) if pattern.fullmatch(word)]
            if any(abs(i-j) <= 4 for i in leaves for j in hits):
                if page["printed"] not in COMPARATIVE_ONLY | OPPOSITE_BLADE_POSITIONS:
                    groups[kind].append(page["printed"])
    return groups


def occupied_pairs(pages, explicit, leaves):
    """Probability of u pairs with any explicit description in a random draw of 2*leaves."""
    sides = 2 * leaves
    if not 0 < sides <= pages or not 0 <= explicit <= pages:
        raise ValueError("Invalid sampling geometry")
    mass = [Fraction() for _ in range(leaves+1)]
    for k in range(max(0, sides-(pages-explicit)), min(sides, explicit)+1):
        draw = Fraction(comb(explicit, k)*comb(pages-explicit, sides-k), comb(pages, sides))
        # Among u occupied leaves, k-u have two marked sides. The rest can face either way.
        for u in range((k+1)//2, min(k, leaves)+1):
            arrangements = comb(leaves,u)*comb(u,k-u)*2**(2*u-k)
            mass[u] += draw*Fraction(arrangements, comb(sides,k))
    if sum(mass) != 1:
        raise ArithmeticError("Occupancy distribution did not normalize")
    return mass


if __name__ == "__main__":
    groups = direct_descriptions()
    print({k: len(v) for k,v in groups.items()})
    mass = occupied_pairs(113, sum(map(len, groups.values())), 16)
    print("Expected marked pairs", float(sum(i*p for i,p in enumerate(mass))))
    for count in (5,6,8,9):
        print(count, "or more", float(sum(mass[count:])))
