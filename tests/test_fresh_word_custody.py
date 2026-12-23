"""Historical custody tests. Only the published support inventory uses historical metadata."""
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from historical_word_custody import RESULT, inventory, load
from historical_word_seal import build, dummy_universe, seed_record, verify_predictions


def test_archive_and_prospective_support():
    assert inventory()==load(RESULT/"support.json")


def test_masked_selections_and_training_groups():
    world=dummy_universe()
    seed=bytes(range(32))
    packet,key=build(seed,world)
    assert build(seed,world)==(packet,key)
    assert build(bytes(reversed(seed)),world)!=(packet,key)
    blind,answers=json.loads(packet),json.loads(key)
    assert set(blind)==set(answers) and len(blind)==2
    symbols=set(blind)
    fake_predictions={}
    for p,data in blind.items():
        candidate_roles=answers[p]["roles"]
        q=candidate_roles["query"]
        assert data["query"]==q and set(candidate_roles.values())==set(data["lists"])
        mappings=answers[p]["answers"]
        assert set(mappings)==set(data["lists"][q]["held"])
        assert sum(bool(row["relative"]) for row in mappings.values())==5
        assert all(len(row["copy"])==1 and len(row["relative"])<=1 for row in mappings.values())
        fake_predictions[p]={}
        for ls,ph in data["lists"].items():
            ids=set(ph["fit"])|set(ph["held"])
            alphabet={s for vocab in ph.values() for f in vocab.values() for s in f}
            all_ids=ids|alphabet|{ls}
            assert len(ph["fit"])==11 and len(ph["held"])==7 and len(ids)==18
            assert not symbols & all_ids and len(all_ids)==len(ids)+len(alphabet)+1
            assert all(len(x)==32 and set(x)<=set("0123456789abcdef") for x in all_ids)
            symbols.update(all_ids)
            if ls!=q:
                fake_predictions[p][ls]={m:{"loss":1,"choices":dict.fromkeys(mappings)}
                                         for m in ("full","length","frequency","position")}
    verify_predictions(packet,fake_predictions)
    first=next(iter(fake_predictions.values()))
    next(iter(first.values()))["full"]["choices"].popitem()
    with pytest.raises(ValueError): verify_predictions(packet,fake_predictions)


def test_reserved_empty_or_torn_binding_is_not_replaced(tmp_path,monkeypatch):
    import historical_word_seal as seal
    monkeypatch.setattr(seal,"dpapi",lambda original,unused:original)  # fixture only
    p=tmp_path/"record"
    p.touch()
    monkeypatch.setattr(seal.secrets,"token_bytes",lambda *args:pytest.fail("reroll attempted"))
    with pytest.raises(ValueError): seed_record(p,{"test":1},True)
    p.write_bytes(b'{"sealed":')
    with pytest.raises(ValueError): seed_record(p,{"test":1},True)
    with pytest.raises(FileNotFoundError): seed_record(tmp_path/"missing",{},False)


def test_identical_seed_restart_and_misbound_recovery(tmp_path,monkeypatch):
    import historical_word_seal as seal
    monkeypatch.setattr(seal,"dpapi",lambda data,unused:data)  # fixture only
    p=tmp_path/"record"
    expected=seed_record(p,{"test":1},True)
    first=p.read_bytes()
    monkeypatch.setattr(seal.secrets,"token_bytes",lambda *args:pytest.fail("reroll attempted"))
    assert seed_record(p,{"test":1},False)==expected
    with pytest.raises(ValueError): seed_record(p,{"test":2},True)
    assert p.read_bytes()==first
