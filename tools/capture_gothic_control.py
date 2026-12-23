"""Restrict the qualified binary capture routine to one new historical edition."""
import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import capture_ittb_control as capture_tool

BASE=Path("results/preparation/20261123_gothic_dictionary")
PREFIX="https://raw.githubusercontent.com/UniversalDependencies/UD_Gothic-PROIEL/r2.15/"
FILES={"readme":("README.md",128*1024),"train":("got_proiel-ud-train.conllu",32*1024**2)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("which",choices=FILES)
    parser.add_argument("attempt",choices=(1,2),type=int)
    args=parser.parse_args()
    # The existing acquisition implementation takes its exact roots and caps
    # from these three module settings. This dedicated process exits after one GET.
    capture_tool.BASE=BASE
    capture_tool.PREFIX=PREFIX
    capture_tool.FILES=FILES
    capture_tool.capture(args.which,args.attempt)


if __name__=="__main__":
    main()
