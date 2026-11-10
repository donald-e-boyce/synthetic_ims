"""Test job"""
"""Ruby translations"""
import numpy as np

from utils import Options, GrainParams, JobInputs


matl = "ruby"

# Base job: all grain parameters are zero.

base_tag = "base"
tag = "test/base"

opts = Options(tag, matl)
grains = GrainParams()
jobs = [JobInputs(opts, grains)]

# Move 5mm in y-direction.
base_tag = "tvec"
tag = "test/tvec-y5"

opts = Options(tag, matl)
grains = GrainParams(tvec=(0.0, 5.0, 0.0))
jobs.append(JobInputs(opts, grains))
