from tools.E1008_input_A import load
from tools.E1008_pairing_A import analyze
def project(desc,expected_counts):return analyze(load(desc,expected_counts))
