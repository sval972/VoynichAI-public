"""Build owned E2276 fixtures without reading any old input archive."""
from pathlib import Path
from unittest.mock import patch
from tools import prepare_hidden_word_context as native,prepare_readable_hidden_context as historical

BASE=Path(__file__).resolve().parents[1]/"results/preparation/20261123_invariant_names/fixtures"


def generate(module,tags,relative):
    # Redirect the earlier fixture builder to exclusive new study directories.
    class FixtureRoot:
        def __truediv__(self,subdir):
            assert subdir==relative
            return BASE
    with patch.object(module,"ROOT",FixtureRoot()):
        for tag in tags:module.prepare(tag)


if __name__=="__main__":
    generate(native,("uninformative",),"results/preparation/20261123_hidden_context")
    generate(historical,("tag","literal"),"results/preparation/20261123_readable_hidden")
