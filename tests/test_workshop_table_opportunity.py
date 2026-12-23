from itertools import product
from tools.workshop_table_opportunity import admits


def test_respacing_respects_the_entire_string():
    words = {"a","ab","ba"}
    generated = {""}
    frontier = {""}
    for _ in range(5):
        frontier = {prefix+w for prefix in frontier for w in words if len(prefix+w)<=5}
        generated.update(frontier)
    for n in range(6):
        for letters in product("ab",repeat=n):
            text = "".join(letters)
            assert admits(text,words,2) == (text in generated)
