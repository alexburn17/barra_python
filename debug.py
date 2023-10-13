from spacetimepy.input.readData import read_data
from spacetimepy.scale.rasterAlign import raster_align
from spacetimepy.scale.rasterTrim import raster_trim
from spacetimepy.objects.fileObject import file_object
from spacetimepy.operations.cubeSmasher import cube_smasher
from spacetimepy.operations.makeCube import make_cube
from spacetimepy.operations.loadCube import load_cube
from spacetimepy.graphics.dataPlot import plot_cube
from spacetimepy.output.writeCSV import write_csv
from spacetimepy.operations.time import cube_time, return_time, scale_time, select_time, expand_time
import matplotlib.pyplot as plt
from spacetimepy.operations.cubeToDataframe import cube_to_dataframe
import plotly.express as px
from osgeo import gdal
import psutil
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import netCDF4 as nc
import xarray as xr
import os
import glob
import time as t

import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)



# read in data set
########################################################################################################################
future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
future_files = glob.glob(future_path+"*.tif")

past_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
past_files = glob.glob(past_path+"*.nc")


# spacetime python
########################################################################################################################
# load data
ds_future = read_data(future_files) # read data
ds_past = read_data(past_files) # read data

# align files
future = raster_align(data = ds_future, SRS = 4326, resolution = 0.083333333)
past = raster_align(data = ds_past, SRS = 4326, resolution = 0.083333333)

# trim files
future = raster_trim(future, method = "corners", ul = [-74, 48], lr = [-66, 42])
past = raster_trim(past, method = "corners", ul = [-74, 48], lr = [-66, 42])

# make time vecs
futureTime = cube_time(start="2040-1-1", length=12, scale = "month") # create spacetime time object
pastTime = cube_time(start="2019-1-1", length=365, scale = "day") # create spacetime time object

# make cubes
future = make_cube(data = future, fileName = "future_cube_.0833.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = futureTime)
past = make_cube(data = past, fileName = "past_cube_.0833.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = pastTime)

# make future delta estimates
monthly_past = scale_time(cube = past, scale = "month", method = "mean") # calculate monthly temp
delta = cube_smasher(eq = "ft - ps", parentCube = future, ft = future, ps = monthly_past, fileName = "delta.nc4") # create deltas
delta_expand = expand_time(cube = delta, target_time = past.get_time(), starting_scale = "month", target_scale = "day") # expand time to day level
future_est = cube_smasher(eq = "d + ps", parentCube = past, d = delta_expand, ps = past, fileName = "future_est.nc4") # create deltas



# GDAL
########################################################################################################################



# GeoPandas
########################################################################################################################












# # PIXEL SIZE PARAMETER SWEEP
# ######################################################################################################################
#
# # the first month of the future
# future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
# firstMonth = glob.glob(future_path+"*.tif")
#
# # create variables for loop
# pixel_size = np.linspace(start = 1, stop = .001, num=20) # pixel sizes
# epsg = [4326] # EPSG codes
# methods = ["near"] # "average", "lanczos", "sum"] # Aggregation Methods
# reps = 10
#
# # storage
# lnth = len(pixel_size) * len(epsg) * len(methods) * reps
# storage = pd.DataFrame(columns = ["EPSG", "ALGORITHM", "PIXEL","SECONDS", "RAM"])
#
# # different EPSG, different pixels different aggregations
# for pixel in pixel_size:
#     for code in epsg:
#         for alg in methods:
#             for r in range(0, reps):
#
#                 first = read_data([firstMonth[0]])
#                 first = raster_align(data = first, SRS = code, resolution = pixel, algorithm = alg)
#                 first = raster_trim(first, method = "corners", ul = [-74, 48], lr = [-66, 42])
#                 dateTimes = cube_time(start = "2040-1-1", length = 1, scale = "month") # create spacetime time object
#
#                 file_name = "data/" + "pixel_" + str(pixel) + "_" + alg + "_" + str(code) + str(r) + ".nc4"
#
#                 tic = t.perf_counter()
#                 make_cube(data = first, fileName = file_name, organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = dateTimes)
#                 toc = t.perf_counter()
#                 sec = toc-tic
#
#                 RAM = psutil.virtual_memory().available / (1024.0 ** 3)
#
#                 storage = storage.append({"EPSG":code, "ALGORITHM":alg, "PIXEL":pixel, "SECONDS":sec, "RAM":RAM}, ignore_index = True)
#
# storage.to_csv('memReps.csv')
#





# first = read_data([future_files[0]])
# first = raster_align(data = first, SRS = 4326, resolution = 0.4)
# preTime = cube_time(start="2019-1-1", length=1, scale = "day") # create spacetime time object
#pre = make_cube(data = first, fileName = "pre_4.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = preTime)

# pre = load_cube("pre_4.nc4") # read cube back in
# cropped = load_cube("future_cube_.0833.nc4")
# future_est = load_cube("future_est.nc4")
# delta = load_cube("delta.nc4")
#
# write_csv(cube=cropped, file_name="cropped.csv")
# write_csv(cube=delta, file_name="delta.csv")
# write_csv(cube=future_est, file_name="future_est.csv")