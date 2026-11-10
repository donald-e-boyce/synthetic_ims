"""Adapter class for numpy array (3D)"""

from hexrd.core.imageseries.load import ImageSeriesAdapter
from hexrd.core.imageseries.imageseriesiter import ImageSeriesIterator

import numpy as np


class DifferenceAdapter(ImageSeriesAdapter):
    """Collection of Images in numpy array

    Parameters
    ----------
    fname: None
       should be None
    data: array (n, m, l)
       3-dimensional data array
    metadata: dict (optional)
       the metadata dictionary
    """

    format = 'difference'

    def __init__(self, fname, **kwargs):
        self.ims_1 = kwargs['ims_1']
        self.ims_2 = kwargs['ims_2']

        self._meta = self.ims_1.metadata
        self._shape = self.ims_1.shape
        self._nframes = len(self.ims_1)

    @property
    def metadata(self):
        """Image sequence metadata"""
        return self._meta

    @property
    def shape(self):
        return self._shape

    @property
    def dtype(self):
        return self.ims_1.dtype

    def __getitem__(self, key):
        return self.ims_1[key] - self.ims_2[key]

    def __iter__(self):
        return ImageSeriesIterator(self)

    def __len__(self):
        return self._nframes
