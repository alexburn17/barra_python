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
#path = "/Users/pburnham/Documents/geospatialData/chelsa_data/min_past/"
#dataPaths = glob.glob(path+"*.tif")

file = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"

dataPaths = [file, file]

# read data from list of files and make a spaceTime file object
ds = read_data(dataPaths)
##########################################################################

# # align the rasters to the same epsg codes and grid size
newObj = raster_align(data=ds, noneVal = -9999) #SRS=4326 resolution = 0.0
#
# # trim the rasters to the same greatest common bounding box
trimmed = raster_trim(newObj, method = "corners", ul = [-74, 48], lr = [-66, 42])
#
# # # create spacetime time object
yearObj = cube_time(start="2000-1-31", length=202, scale = "year")


# # make the aligned file object into a cube with a time element (writes the new file to disk)
ds = make_cube(data = trimmed, fileName = "test.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = yearObj)

print(ds.get_time())

#plot_cube(cube=ds, plot_type="timeseries", show_plot=False)

