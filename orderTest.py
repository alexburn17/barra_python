from __future__ import division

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

import psutil
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import xarray as xr
import os
import glob
import time as t
from itertools import accumulate
from datetime import datetime, timedelta

import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)



# read in data set
########################################################################################################################
future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
future_files = sorted(glob.glob(future_path+"*.tif"))

past_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
past_files = glob.glob(past_path+"*.nc")


# GDAL
########################################################################################################################
from osgeo import gdal
from osgeo import osr
import numpy as np
import netCDF4 as nc

# load gdal dataset
clim_files = [] # list of datasets
for file in future_files:
    clim_files.append(gdal.Open(file))

clim_files.append(gdal.Open(past_files[0])) # past data as last file in list



start_time = t.time()

# rescale data
scaled_ds = []
for file in clim_files:
    scaled_ds.append(gdal.Warp('', file, targetAlignedPixels=True, dstSRS="EPSG:4326", format='VRT',
    xRes=0.083333333, yRes=-0.083333333, resampleAlg="near"))

# crop data
trim_ds = []
for ds in scaled_ds:
    trim_ds.append(gdal.Translate('', ds, projWin = [-74, 48, -66, 42], format='VRT'))



# extract time, lat, lon and data for each dataset
# get lat and lon
def lat_lon_extract(data):
    # get geotrans data
    ulx, xpix, xskew, uly, yskew, ypix  = data.GetGeoTransform()
    # get lat and lon vectors
    my=np.arange(start=0, stop=data.RasterYSize)
    mx=np.arange(start=0, stop=data.RasterXSize)
    latVec = np.multiply(my, ypix) + uly
    lonVec = np.multiply(mx, xpix) + ulx
    return latVec, lonVec

lat_f, lon_f = lat_lon_extract(data = trim_ds[0]) # FUTURE
lat_p, lon_p = lat_lon_extract(data = trim_ds[-1]) # PAST


# get  future data
tempMat = []
for i in range(len(trim_ds)-1):
    band = trim_ds[i].GetRasterBand(1).ReadAsArray()
    tempMat.append(band)
future_dat = np.stack(tempMat, axis=2)

# get past data
tempMat = []
for i in range(trim_ds[-1].RasterCount):
    band = trim_ds[-1].GetRasterBand(i+1).ReadAsArray()
    tempMat.append(band)
past_dat = np.stack(tempMat, axis=2)




end_time = t.time()
st = end_time - start_time
print("Original:", st)





start_time = t.time()

#
# scaled_ds = []
# for file in clim_files:
#     scaled_ds.append(gdal.Warp('', file, dstSRS="EPSG:4326", format='VRT'))
#
#
# # crop data
# trim_ds = []
# for ds in scaled_ds:
#     trim_ds.append(gdal.Translate('', ds, projWin = [-74, 48, -66, 42], format='VRT'))

crop_bounds = [-74, 48, -66, 42]

# rescale data
pixel_ds = []
for file in clim_files:
    pixel_ds.append(gdal.Warp('', file, targetAlignedPixels=True, format='VRT',
    xRes=0.083333333, yRes=-0.083333333, resampleAlg="near", outputBounds=crop_bounds, cropToCutline=True))



# extract time, lat, lon and data for each dataset
# get lat and lon
def lat_lon_extract(data):
    # get geotrans data
    ulx, xpix, xskew, uly, yskew, ypix  = data.GetGeoTransform()
    # get lat and lon vectors
    my=np.arange(start=0, stop=data.RasterYSize)
    mx=np.arange(start=0, stop=data.RasterXSize)
    latVec = np.multiply(my, ypix) + uly
    lonVec = np.multiply(mx, xpix) + ulx
    return latVec, lonVec

lat_f, lon_f = lat_lon_extract(data = pixel_ds[0]) # FUTURE
lat_p, lon_p = lat_lon_extract(data = pixel_ds[-1]) # PAST


# get  future data
tempMat = []
for i in range(len(pixel_ds)-1):
    band = pixel_ds[i].GetRasterBand(1).ReadAsArray()
    tempMat.append(band)
future_dat = np.stack(tempMat, axis=2)

# get past data
tempMat = []
for i in range(pixel_ds[-1].RasterCount):
    band = pixel_ds[-1].GetRasterBand(i+1).ReadAsArray()
    tempMat.append(band)
past_dat = np.stack(tempMat, axis=2)




end_time = t.time()
st = end_time - start_time
print("New:", st)






# # extract time, lat, lon and data for each dataset
# # get lat and lon
# def lat_lon_extract(data):
#     # get geotrans data
#     ulx, xpix, xskew, uly, yskew, ypix  = data.GetGeoTransform()
#     # get lat and lon vectors
#     my=np.arange(start=0, stop=data.RasterYSize)
#     mx=np.arange(start=0, stop=data.RasterXSize)
#     latVec = np.multiply(my, ypix) + uly
#     lonVec = np.multiply(mx, xpix) + ulx
#     return latVec, lonVec
#
# lat_f, lon_f = lat_lon_extract(data = trim_ds[0]) # FUTURE
# lat_p, lon_p = lat_lon_extract(data = trim_ds[-1]) # PAST
#
# # get  future data
# tempMat = []
# for i in range(len(trim_ds)-1):
#     band = trim_ds[i].GetRasterBand(1).ReadAsArray()
#     tempMat.append(band)
# future_dat = np.stack(tempMat, axis=2)
#
# # get past data
# tempMat = []
# for i in range(trim_ds[-1].RasterCount):
#     band = trim_ds[-1].GetRasterBand(i+1).ReadAsArray()
#     tempMat.append(band)
# past_dat = np.stack(tempMat, axis=2)
#
# # setup to split array by month
# days_of_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
# running_month = list(accumulate(days_of_month[:-1]))
# split_month = np.split(ary = past_dat, indices_or_sections = running_month, axis=2)
#
# # calculate monthly averages
# monList = []
# for mat in split_month:
#     monList.append(mat.mean(axis=2))
# mon_mean = np.stack(monList, axis=2)
#
# # calculate delta
# delta = future_dat - mon_mean
#
# # expand delta
# outList = []
# for i in range(len(days_of_month)):
#     outList.append(np.tile(delta[:,:,i], (days_of_month[i], 1, 1)))
# expanded_delta = np.moveaxis(a = np.concatenate(outList, axis = 0), source = [0, 1, 2], destination = [2, 0, 1])
#
# # future estimate
# future_est = past_dat + expanded_delta
#
# end_time = t.time()
# gdal_time = end_time - start_time
#
#
