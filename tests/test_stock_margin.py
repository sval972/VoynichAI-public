from itertools import product

import pytest

from tools.stock_margin import fixed_cut, layers, lower_witness, path_count, universal
from tools.stock_margin_check import check_lower, check_universal, graph_counts, margins
from tools.stock_margin_controls import toy


def test_cube_exchange():
    assert toy()["original_cuts"] == [(1,4)]


def test_graph_with_short_strings_and_empty_pieces():
    words = ["a","b","ab","cb","aab","aac","bab"]
    graph = layers(words)
    expected = {1:2,2:2,3:4}
    assert graph_counts(words) == {n:path_count(g) for n,g in graph.items()} == expected
    fixed = fixed_cut(graph)
    for fn,inp in ((universal,graph),(check_universal,words)):
        assert fn(inp,fixed)
        assert not fn(inp,[[""],[""],words])
        assert not fn(inp,[[""],[""],["ab","cb","aab","aac","bab","bac"]])


def test_integer_witness_and_tamper():
    words = sorted(map("".join,product("ab",("cxd","exf"),"gh")))
    new = sorted(set(words)-{"acxdg","bexfh"}|{"acxfh","bexdg"})
    check_lower(words,new,lower_witness(new,6))
    with pytest.raises(AssertionError):
        check_lower(words,new,{"lower":3,"charges":[]})
    with pytest.raises(AssertionError):
        check_lower(words,new[:-1],{"lower":1,"charges":[]})
    with pytest.raises(AssertionError):
        margins(words+[words[0]])
