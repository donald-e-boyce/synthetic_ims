"""Generate a frame-cache imageseries from synthetic diffraction data.

Each frame corresponds to a single omega step. Spot positions are computed
via ``HedmInstrument.simulate_rotation_series`` and then binned into frames
based on their omega value.

To Do
-----
- Allow for general detector, not just the first one in the instrument.
- Add argument for setting ring exclusions/inclusions externally.
- Add grain parameters for any number of grains
"""
from collections import namedtuple
import logging

import numpy as np

logger = logging.getLogger(__name__)

ZERO_VEC = [0.0, 0, 0]
IDENTITY = [1.0, 1, 1, 0, 0, 0]

_flds = ["ori", "tvec", "vinv"]
_dflts = [ZERO_VEC, ZERO_VEC, IDENTITY]
_GrainParams = namedtuple("_GrainParams", _flds, defaults=_dflts)


class GrainParams(_GrainParams):
    """Parameters describing a single grain.

    Parameters
    ----------
    ori : array-like, shape (3,)
        Orientation (exponential map representation).
    tvec : array-like, shape (3,)
        Translation vector (grain centroid in the lab frame).
    vinv : array-like, shape (6,)
        Inverse of the stretch tensor (upper-triangular Voigt form).
    """

    @property
    def parameters(self):
        """Return grain parameters as a single-element list of concatenated arrays.

        The list format matches the input expected by
        ``HedmInstrument.simulate_rotation_series``.
        """
        return [np.r_[self.ori, self.tvec, self.vinv]]

    def __repr__(self):
        return (
            f"GrainParams(\n"
            f"  orientation: {self.ori}\n"
            f"  translation: {self.tvec}\n"
            f"   V-inverse: {self.vinv}\n"
            f")"
        )


class SyntheticImageSeries:
    """Generate a frame-cache imageseries from synthetic diffraction data.

    Parameters
    ----------
    material : hexrd material instance
        Material whose plane data drives the diffraction simulation.
    instrument : HedmInstrument
        HEDM instrument.  Only the first detector is used.
    nframes : int, optional
        Number of omega frames covering 0–360°.  Default is 1440
        (0.25° steps).
    """

    def __init__(self, material, instrument, nframes=1440):
        self.material = material
        self.instrument = instrument
        self.nframes = nframes

        # This just uses one panel for now.
        det_keys = list(instrument.detectors.keys())
        self.panel_key = det_keys[0]
        self.panel = self.instrument.detectors[self.panel_key]

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def use_rings(self, rings):
        """Restrict the simulation to the specified diffraction rings.

        All rings are excluded by default; only those listed in *rings*
        are included.

        Parameters
        ----------
        rings : array-like of int
            Indices of rings to include.
        """
        pd = self.material.plane_data
        exclude = np.ones_like(pd.exclusions)  # start: exclude everything
        exclude[rings] = 0                      # include requested rings
        pd.exclusions = exclude


    def xy_to_pixel(self, pts_arr, nr, nc, offx, offy):
        """Convert x, y detector coordinates to pixel indices

        Parameters
        ----------
        pts_arr: array
           array (n, 2) of x, y pairs

        Returns
        -------
        row, col: array
            arrays (n) of pixel row and column indices
        """
        xwidth = 2.0 * offx
        xarr = pts_arr[:, 0]

        # If column increases with x:
        col = np.floor(nc * (xarr + offx) / xwidth).astype(np.int64)

        # If column decreases with x:
        # col = nc - np.ceil(nc * (xarr + offx) / xwidth).astype(np.int64)


        # Now do y-direction (rows).
        ywidth = 2.0 * offy
        yarr = pts_arr[:, 1]

        # If row increases with y:
        row = np.floor(nr * (yarr + offy) / ywidth).astype(np.int64)

        # If row decreases with y:
        row = nr - np.ceil(nr * (yarr + offy) / ywidth).astype(np.int64)

        return row, col

    def write_imageseries(self, grains, fname, rings=None):
        """Generate a frame-cache imageseries and save it to *fname*.

        Parameters
        ----------
        grains : GrainParams
            Grain parameters passed to the rotation-series simulation.
        fname : str or Path
            Output path for the compressed ``.npz`` frame-cache file.
        rings : list or array, optional
            Ring indices to include.  If ``None``, all rings are used.

        Notes
        -----
        ``simulate_rotation_series`` returns a dict keyed by detector.
        For each detector the value is a tuple whose elements are:

        ``(valid_ids, valid_hkls, valid_angs, valid_xys, ...)``

        ``valid_angs[grain_idx]`` has columns ``[tth, eta, ome]``.
        ``valid_xys[grain_idx]`` has columns ``[x, y]`` in detector
        coordinates (origin at panel centre).
        """
        if rings is not None:
            self.use_rings(rings)

        print("grain parameters: ", grains.parameters)
        results = self.instrument.simulate_rotation_series(
            self.material.plane_data,
            grains.parameters,
        )

        geres = results[self.panel_key]
        angs = geres[2][0]   # shape (N, 3): tth, eta, ome
        xy   = geres[3][0]   # shape (N, 2): x, y

        ome_sim = angs[:, 2]     # omega column

        logger.debug("simulate_rotation_series: %d spots", len(ome_sim))

        # ------------------------------------------------------------------
        # Bin spots into frames by omega value.
        # omega is shifted from [-π, π] to [0, 2π] before binning.
        # ------------------------------------------------------------------
        nframes = self.nframes
        two_pi = 2.0 * np.pi
        ome = np.where(ome_sim < 0, ome_sim + two_pi, ome_sim)
        frame_indices = np.floor(ome * (nframes / two_pi)).astype(int) % nframes

        imagelist = [[] for _ in range(nframes)]
        for i, frame in enumerate(frame_indices):
            imagelist[frame].append(xy[i])

        # ------------------------------------------------------------------
        # Convert (x, y) detector coordinates to pixel (row, col).
        # The coordinate origin is at the panel centre.
        # ------------------------------------------------------------------
        panel = self.instrument.detectors[self.panel_key]
        nr, nc = panel.rows, panel.cols
        offx, offy = self.offsets
        fill_value = 10.0

        framelist = []
        for f in range(nframes):
            pts_list = imagelist[f]
            n = len(pts_list)
            if n == 0:
                framelist.append(np.zeros((0, 3), dtype=np.int64))
                continue

            pts_arr = np.array(pts_list)          # shape (n, 2): x, y

            # Debugging.
            pixel_ij_hx = self.panel.cartToPixel(pts_arr, pixels=True)
            row, col = pixel_ij_hx[:, 0],  pixel_ij_hx[:, 1]

            # This section was used to verify that our xy_to_pixel() method
            # gives the same answer as the detector method cartToPixel().
            #
            # row, col = self.xy_to_pixel(pts_arr, nr, nc, offx, offy)
            # assert np.all(col == col_hx)
            # assert np.all(row == row_hx)

            val = np.full(n, fill_value, dtype=np.int64)
            framelist.append(np.stack([row, col, val], axis=1))

        # ------------------------------------------------------------------
        # Pack into the frame-cache dictionary and save.
        # ------------------------------------------------------------------
        d = {}
        for i, f in enumerate(framelist):
            d[f"{i}_row"]  = f[:, 0]
            d[f"{i}_col"]  = f[:, 1]
            d[f"{i}_data"] = f[:, 2]

        d['shape']   = (nr, nc)
        d['nframes'] = nframes
        d['dtype']   = 'int64'

        delta = 360.0 / nframes
        a = np.arange(0.0, 360.0, delta)
        d['omega'] = np.stack((a, a + delta), axis=1)

        fname.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(fname, **d)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def offsets(self):
        """Half-extents of the detector in physical units (x, y).

        Returns the distance from the panel centre to its edge in the
        column (x) and row (y) directions.

        Returns
        -------
        offx : float
            Half-width in the column direction.
        offy : float
            Half-height in the row direction.
        """
        panel = self.instrument.detectors[self.panel_key]
        dx = panel.pixel_size_col / 2.0
        dy = panel.pixel_size_row / 2.0
        nr, nc = panel.rows, panel.cols
        return nc * dx, nr * dy
