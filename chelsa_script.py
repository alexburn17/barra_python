from spacetime.input.readData import read_data
from spacetime.scale.rasterAlign import raster_align
from spacetime.scale.rasterTrim import raster_trim
from spacetime.objects.fileObject import file_object
from spacetime.operations.cubeSmasher import cube_smasher
from spacetime.operations.makeCube import make_cube
from spacetime.operations.loadCube import load_cube
from spacetime.graphics.dataPlot import plot_cube
from spacetime.output.writeCSV import write_csv
from spacetime.operations.time import cube_time, return_time, scale_time, select_time
import matplotlib.pyplot as plt
from spacetime.operations.cubeToDataframe import cube_to_dataframe
import glob

from osgeo import gdal
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import netCDF4 as nc
import xarray as xr
import re
from itertools import accumulate
import tracemalloc
import tqdm as tqdm
import os
import glob

# read in data set
########################################################################################################################
path = "/Users/pburnham/Documents/geospatialData/chelsa_data/min_future/"
dataPaths = glob.glob(path+"*.tif")

# # clean climatologies
# #########################################################################
# # read data from list of files and make a spaceTime file object
# ds = read_data(dataPaths)
#
# # align the rasters to the same epsg codes and grid size
# newObj = raster_align(data=ds, noneVal = 0.0, SRS=4326)
#
# # trim the rasters to the same greatest common bounding box
# trimmed = raster_trim(newObj, method = "corners", ul = [-74, 48], lr = [-66, 42])
#
# # create spacetime time object
# yearObj = cube_time(start="2030-1-1", length=12, scale = "month")
#
# # make the aligned file object into a cube with a time element (writes the new file to disk)
# ds = make_cube(data = trimmed, fileName = "min_future.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = yearObj)
# #########################################################################



# load in cubes
maxtf = load_cube("max_temp_future.nc4")
maxtp = load_cube("max_temp_past.nc4")
mintf = load_cube("min_temp_future.nc4")
mintp = load_cube("min_temp_past.nc4")
pref = load_cube("precip_future.nc4")
prep = load_cube("precip_past.nc4")

# create deltas
maxDelta = cube_smasher(eq = "a - b", parentCube = maxtf, a = maxtp, b = maxtf)
minDelta = cube_smasher(eq = "a - b", parentCube = mintf, a = mintp, b = mintf)
precipDelta = cube_smasher(eq = "a - b", parentCube = pref, a = prep, b = pref)


# write out nc4 files
make_cube(data = maxDelta, fileName = "max_temp_delta.nc4")
make_cube(data = minDelta, fileName = "min_temp_delta.nc4")
x = make_cube(data = precipDelta, fileName = "precip_delta.nc4")

plot_cube(minDelta, plot_type="timeseries", show_plot = True)



