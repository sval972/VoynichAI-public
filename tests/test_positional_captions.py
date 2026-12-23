from random import Random
from src.statistics.positional_caption_cycles import bound, capacities


def test_true_counter_optional_missing_reverse_variable_prefix_and_fixed_terminal():
    rng = Random(2316)
    for base in (2,3,7,17,40):
        start = 37
        ws = [("h"+str(i//base)+"x"+chr(65+i%base)+"tag")[::-1] for i in range(start,start+15)]
        rng.shuffle(ws)
        assert bound(ws[:12],15,True)["joint"]["floor"]==0


def test_two_margins_and_all_word_widths_can_force_errors():
    words = [chr(97+i)*(i+1) for i in range(15)]
    assert bound(words,15,True)["joint"]["floor"]>0
    assert capacities(15,7,True)==([3,2,2,2,2,2,2],3)
    assert bound([],15,True)["joint"]["floor"]==0


def test_arbitrary_corruption_cannot_raise_bound_above_changes():
    words = [chr(97+i//4)+chr(109+i%4) for i in range(15)]
    for j in range(1,5):
        corrupted = ['zzzzzz']*j+words[j:]
        assert bound(corrupted,15,True)["joint"]["floor"]<=j
