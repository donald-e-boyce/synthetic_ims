"""Base job for ruby"""
import numpy as np

from utils import Options, GrainParams, JobInputs


matl = "ruby"
base_tag = "base"
det = "200x"
det = "dexela-mono"
det = "1000x"
det = "2000x"
det = "4000x"

opts = Options(f"{base_tag}/{det}", matl, detector=det)
grains = GrainParams()

jobs = [JobInputs(opts, grains)]
