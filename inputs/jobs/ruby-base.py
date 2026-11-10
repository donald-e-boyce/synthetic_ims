"""Base job for ruby"""
import numpy as np

from utils import Options, GrainParams, JobInputs


matl = "ruby"
base_tag = "base"

opts = Options(f"{base_tag}-1000x", matl, detector="1000x")
grains = GrainParams()

jobs = [JobInputs(opts, grains)]
