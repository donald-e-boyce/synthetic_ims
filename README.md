# Synthetic ImageSeries
Generate synthetic imageseries from material, detector and grain parameters.

Use the `setup_job.py` script to run a sequence of jobs.  The jobs are defined in a module inside the `inputs/jobs` directory. Don't forget the `-m` option (I should take that out!). The command below runs a sequence of jobs testing orientations. It generates the imageseries for rotations of 20, 30 and 40 degrees about each coordinate axis. Then it generates the config module using that imageseries and then runs `hexrd fit-grains` on that file.  The outputs are in the `outputs` directory.
```
(hexrd-py314) python cli/setup_job.py -m inputs/jobs/ruby-ori.py

```

To view the results nicely, use the `cli/view_grains.py` scripts.
```
(hexrd-py314) python cli/view_grains.py outputs/ruby-ori/1000x/x-20/grains.npz
number of grains: 1
  completeness: 100.0%
centroids (mm):  [-0. -0. -0.]
 ori vec (deg):  [20. -0.  0.]
       stretch:  [ 1.0001  1.      0.9998 -0.0003 -0.     -0.    ]

```
