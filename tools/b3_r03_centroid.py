"""Reuse one pure reference calculation inside the monitored score pass only."""
from collections import OrderedDict
from unittest.mock import patch

from tools import b3_r02_transport as transport
from tools import phase1_whole_work_reader as reader

original_centroid = reader.centroid
original_score = transport.score


def immutable(*args, **kwargs):
    raise TypeError("read-only reference profile")


class FrozenDict(dict):
    __setitem__ = __delitem__ = update = clear = pop = popitem = setdefault = __ior__ = immutable
    __init__ = immutable


class FrozenList(list):
    __setitem__ = __delitem__ = append = extend = insert = pop = remove = clear = immutable
    __iadd__ = __imul__ = reverse = sort = __init__ = immutable


def freeze(value):
    if isinstance(value, dict):
        obj = dict.__new__(FrozenDict)
        dict.update(obj, ((k, freeze(v)) for k,v in value.items()))
        return obj
    if isinstance(value, list):
        obj = list.__new__(FrozenList)
        list.extend(obj, map(freeze, value))
        return obj
    assert value is None or type(value) in (str,int,float,bool)
    return value


class ReferenceCentroids:
    def __init__(self, rows, profiles):
        self.allowed = {}
        self.cached = OrderedDict()
        self.keys = 0
        for sig in dict.fromkeys(r["sig"] for r in rows if r["stage"]=="reference"):
            record = profiles[sig]
            if record is None:
                continue  # r02 retains this slot and train() grades its bank as incomplete.
            record["profiles"] = freeze(record["profiles"])
            for versions in record["profiles"].values():
                for view in versions.values():
                    if view is not None:
                        self.allowed[id(view)] = view

    def __call__(self, rows):
        key = tuple(map(id, rows))
        if any(self.allowed.get(i) is not r or r is None for i,r in zip(key,rows,strict=True)):
            raise ValueError("centroid outside static references")
        if key in self.cached:
            self.cached.move_to_end(key)
            return self.cached[key][0]
        result = freeze(original_centroid(rows))
        size = 1 if result is None else sum(len(v) if isinstance(v,dict) else 1 for v in result.values())
        if size <= 200000:
            while len(self.cached)>=128 or self.keys+size>200000:
                _, (_,old_size) = self.cached.popitem(last=False)
                self.keys -= old_size
            self.cached[key] = result,size
            self.keys += size
        return result


def score(rows, profiles, folder, *, practice):
    memo = ReferenceCentroids(rows, profiles)
    with patch.object(reader,"centroid",memo):
        return original_score(rows,profiles,folder,practice=practice)


def execute_pass(root, mode, inputs, practice):
    if mode == "audit":
        return transport.execute_pass(root,mode,inputs,practice)
    assert mode == "score"
    with patch.object(transport,"score",score):
        return transport.execute_pass(root,mode,inputs,practice)
