"""Core functionality for synthetic imageseries generation and testing"""
from collections import namedtuple

from utils.hexrd_job import HexrdJob, Options
from utils.synthetic_imageseries import SyntheticImageSeries, GrainParams


# Simple JobInputs class.
JobInputs = namedtuple("JobInputs", ["options", "grains"])
