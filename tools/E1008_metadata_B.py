from tools.E1008_input_B import load
from tools.E1008_pairing_B import analyze
def project(desc,expected_counts):return analyze(load(desc,expected_counts))
