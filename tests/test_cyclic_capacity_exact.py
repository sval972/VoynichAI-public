"""Packet-runnable subproblem check without native or historical inputs."""
from itertools import product
from tools.audit_cyclic_capacity import exhaustive_tiny,verify_witness
from tools.cyclic_capacity import optimize


def test_arbitrary_partitions():
    for a,b in product(map("".join,product("xyz",repeat=3)),repeat=2):
        for ghost in (False,True):
            s=[a,b]
            ref=exhaustive_tiny(s,ghost)
            res=optimize(s,ghost)
            assert res["lower"]==res["upper"]==ref
            assert verify_witness(s,res["classes"],invisible=ghost)==ref

if __name__=="__main__":test_arbitrary_partitions()
