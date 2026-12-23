from tools.basel_1484_grade import category, match, norm


def test_planted_vs_lexical_initial():
    assert match(["nomen"],True,["xnomen"],False,True)
    assert not match(["nomen"],True,["nomen"],False,True)
    assert match(["omen"],True,["nomen"],False,True)
    assert norm("Æſtus.")=="aestus" and norm("Jūnĭus")==norm("iūnĭus")
    assert norm("āqua",True)=="qua"


def test_fields_and_alternatives():
    assert match(["pars",None],False,["pars"],False,False)
    assert match(["pars",None],False,["pars"],True,False) is None
    assert match(["pars","altera"],True,["pars","prima"],True,False) is False
    assert category(True,None)=="unreadable" and category(None,False)=="unreadable"
    assert category(True,True)=="ambiguous" and category(False,False)=="absent"
    assert category(False,True)=="wrong_unique" and category(True,False)=="correct_unique"
