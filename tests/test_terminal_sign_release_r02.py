"""Challenge the r02 envelope gate without any native material."""
import pytest

from tools.terminal_sign_release_r02 import ID, PARENT, NAME, STAGE, digest, validate


def envelope(request_id=ID,verdict=b"PROCEED AS FROZEN\n",packet=b"mock packet"):
    prompt=b"mock prompt"
    hashes=dict(packet_sha256=digest(packet),prompt_sha256=digest(prompt))
    return [dict(id=request_id,stage=STAGE,parent_id=PARENT,expected_filename=NAME,**hashes),
            dict(id=request_id,packet_sha256=digest(packet)),dict(id=request_id,claim_token="mock-A"),
            dict(id=request_id,claim_token="mock-A",filename=NAME,result_sha256=digest(verdict),**hashes),
            dict(id=request_id,parent_id=PARENT,disposition="consumed",result_sha256=digest(verdict),**hashes),
            packet,prompt,verdict]


def test_wrong_round_or_adverse_r02_denied():
    validate(*envelope())
    with pytest.raises(ValueError):
        validate(*envelope(PARENT))
    for verdict in (b"REVISE BEFORE SCORING\n", b"STOP\n"):
        with pytest.raises(ValueError):
            validate(*envelope(verdict=verdict))


def test_wrong_packet_rehashed_after_confirmation_or_wrong_claim_denied():
    original=envelope()
    changed=envelope(packet=b"substituted synthetic bytes")
    changed[1]=original[1]
    with pytest.raises(ValueError):
        validate(*changed)
    original[3]["claim_token"]="mock-B"
    with pytest.raises(ValueError):
        validate(*original)
