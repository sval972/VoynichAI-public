"""Check historical rows and phase ambiguity without loading any Voynich text."""

from tools.zodiac_term_controls import SIGNS, expand, protocols, riley, robbins


def differing_cells(left, right):
    return [i for i, (a, b) in enumerate(zip(left, right, strict=True)) if a != b]


def hidden_under_rotation(left, right, missing):
    """Can a common rotation hide all differences at the single missing index?"""
    size = len(left)
    differences = differing_cells(left, right)
    return any(
        all((index - shift) % size == missing for index in differences)
        for shift in range(size)
    )


def main():
    egypt, other = robbins()
    valens = riley()
    controls = dict(protocols(egypt, other, valens))
    near = controls["move_first_boundary"]
    print("Sign, Egyptian/Valens, alternate/Valens, Egyptian/near, maskable sites")
    for sign, a, b, c, d in zip(SIGNS, egypt, other, valens, near, strict=True):
        a, b, c, d = map(expand, (a, b, c, d))
        print(sign, len(differing_cells(a, c)), len(differing_cells(b, c)),
              len(differing_cells(a, d)),
              sum(hidden_under_rotation(a, d, i) for i in range(len(a))))
    print("Wrong collections exactly equal to Valens:", [
        name for name, rows in controls.items()
        if name not in {"Egyptian", "Valens"} and rows == valens
    ])


if __name__ == "__main__":
    main()
