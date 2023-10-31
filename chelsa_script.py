from spacetime.input.readData import read_data
from spacetime.scale.rasterAlign import raster_align
from spacetime.scale.rasterTrim import raster_trim
from spacetime.objects.fileObject import file_object
from spacetime.operations.cubeSmasher import cube_smasher
from spacetime.operations.makeCube import make_cube
from spacetime.operations.loadCube import load_cube
from spacetime.graphics.dataPlot import plot_cube
from spacetime.output.writeCSV import write_csv
from spacetime.operations.time import cube_time, return_time, scale_time, select_time, expand_time
import matplotlib.pyplot as plt
from spacetime.operations.cubeToDataframe import cube_to_dataframe
import plotly.express as px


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
from spacetimeraster.input import readData




# read in data set
########################################################################################################################
path = "/Users/pburnham/Documents/geospatialData/chelsa_data/min_future/"
dataPaths = glob.glob(path+"*.tif")

path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
dataPaths = glob.glob(path+"*.nc")

# path = ""
# dataPaths = glob.glob(path+"*me_tmin_2021.nc")


#path = "rasters/"
#dataPaths = glob.glob(path+"*grid07_biomass_produced-2021.tif")


# # clean climatolagies
# ########################################################################
# read data from list of files and make a spaceTime file object
ds = sp.read_data(dataPaths)

print(ds.get_lat())

# align the rasters to the same epsg codes and grid size
#newObj = raster_align(data=ds, noneVal = -9999, SRS=4326)

# trim the rasters to the same greatest common bounding box
#trimmed = raster_trim(newObj)

# create spacetime time object
#yearObj = cube_time(start="2021-1-1", length=365, scale = "day")
#
# make the aligned file object into a cube with a time element (writes the new file to disk)
#ds = make_cube(data = trimmed, fileName = "biomass07.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime")#, timeObj = yearObj)
#


#write_csv(ds, "biomass07.csv")

#plot_cube(ds, plot_type="space", show_plot = True, summary = "min")


# ds = scale_time(ds, scale = "year", method = "mean")
#
# make_cube(ds, "me_scaled.nc4")
#
#
# new = load_cube("me.nc4")
#
#
# data = {'catagory': ['a', 'a', 'a', 'b', 'b', 'b'],
#         'value': [1200, 150, 300, 450, 200, 120]
#         }
#
# df = pd.DataFrame(data)






# # #########################################################################


# soyBean = load_cube("soyBean.nc4")
# soybean_data = soyBean.get_data_array()
#
# # write_csv(soyBean, "soyBean.csv")
#
# #plot_cube(soyBean, plot_type="space", show_plot = True, summary = "min")
#
# print(new.get_spatial_ref())






# # clean climatolagies
# ########################################################################
# # read data from list of files and make a spaceTime file object
# ds = read_data(dataPaths)
#
# # align the rasters to the same epsg codes and grid size
# newObj = raster_align(data=ds, noneVal = 0.0, SRS=4326, resolution = 0.008331299)
#
# # trim the rasters to the same greatest common bounding box
# trimmed = raster_trim(newObj, method = "corners", ul = [-74, 48], lr = [-66, 42])
#
# # create spacetime time object
# yearObj = cube_time(start="2030-1-1", length=12, scale = "month")
#
# # make the aligned file object into a cube with a time element (writes the new file to disk)
# ds = make_cube(data = trimmed, fileName = "precip_future.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = yearObj)
#
# #plot_cube(ds, plot_type="timeseries", show_plot = True, summary = "min")
# # #########################################################################





# clean daily data
########################################################################
# #read data from list of files and make a spaceTime file object
# ds = read_data(dataPaths)
#
# # align the rasters to the same epsg codes and grid size
# newObj = raster_align(data=ds, noneVal = 0.0, SRS=4326, resolution = 0.008331299)
#
# # trim the rasters to the same greatest common bounding box
# trimmed = raster_trim(newObj, method = "corners", ul = [-74, 48], lr = [-66, 42])
#
# # create spacetime time object
# yearObj = cube_time(start="2019-1-1", length=365, scale = "day")
#
# #make the aligned file object into a cube with a time element (writes the new file to disk)
# ds = make_cube(data = trimmed, fileName = "2020_tmax_day.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = yearObj)
#########################################################################


# #read in delta data
# deltaPrecip = load_cube("precip_delta.nc4")
# # deltaMin = load_cube("min_temp_delta.nc4")
# # deltaMax = load_cube("max_temp_delta.nc4")
# print(deltaPrecip.get_lat())

# #read in day data
# precipDay = load_cube("2019_precip_day.nc4")
# tmaxDay = load_cube("2019_tmax_day.nc4")
# tminDay = load_cube("2019_tmin_day.nc4")
# precipDay2020 = load_cube("2020_precip_day.nc4")
# tmaxDay2020 = load_cube("2020_tmax_day.nc4")


# # expand time dimension to daily
# deltaPrecip_day = expand_time(cube = deltaPrecip, target_time = precipDay.get_time())
# deltaTmax_day = expand_time(cube = deltaMax, target_time = tmaxDay.get_time())
# deltaTmin_day = expand_time(cube = deltaMin, target_time = tminDay.get_time())


# # add the deltas to the cube
# precipSums = cube_smasher(eq = "a * b", parentCube = precipDay, a = deltaPrecip_day, b = precipDay)
# tmaxSums = cube_smasher(eq = "a + b", parentCube = tmaxDay, a = deltaTmax_day, b = tmaxDay)
# tminSums = cube_smasher(eq = "a + b", parentCube = tminDay, a = deltaTmin_day, b = tminDay)
# precipSums2020 = cube_smasher(eq = "a * b", parentCube = precipDay2020, a = deltaPrecip_day, b = precipDay2020)


# # write out nc4 files
# make_cube(data = precipSums, fileName = "precip_sum.nc4")
# make_cube(data = tmaxSums, fileName = "tmax_sum.nc4")
# make_cube(data = tminSums, fileName = "tmin_sum.nc4")
# make_cube(data = precipSums2020, fileName = "precip_sum2020.nc4")


# test sum data sets
# sumPrecip = load_cube("precip_sum.nc4")
# sumMin = load_cube("tmin_sum.nc4")
# sumMax = load_cube("tmax_sum.nc4")


# x = sumMin.get_data_array()[0,:,:]
# plt.imshow(x)
# plt.show()


#plot_cube(sumMax, plot_type="timeseries", show_plot = True, summary = "mean")





#plot_cube(precipDay, plot_type="timeseries", show_plot = True, summary = "mean")

# x = precipDay.get_data_array()[0,:,:]
#
# plt.imshow(x)
# plt.show()


# make deltas
# #########################################################################
# #load in cubes
# maxtf = load_cube("max_future.nc4")
# maxtp = load_cube("max_past.nc4")
# mintf = load_cube("min_future.nc4")
# mintp = load_cube("min_past.nc4")
# pref = load_cube("precip_future.nc4")
# prep = load_cube("precip_past.nc4")


# pDelta = load_cube("precip_delta.nc4")
#
# plot_cube(pDelta, plot_type="timeseries", show_plot = True, summary = "mean")
#
#




# # create deltas
# maxDelta = cube_smasher(eq = "(b*.1-273.15) - (a*.1-273.15)", parentCube = maxtf, a = maxtp, b = maxtf)
# minDelta = cube_smasher(eq = "(b*.1-273.15) - (a*.1-273.15)", parentCube = mintf, a = mintp, b = mintf)
# precipDelta = cube_smasher(eq = "(b*.1) / (a*.1)", parentCube = pref, a = prep, b = pref)

#
#
# # write out nc4 files
# make_cube(data = maxDelta, fileName = "max_temp_delta.nc4")
# make_cube(data = minDelta, fileName = "min_temp_delta.nc4")
# make_cube(data = precipDelta, fileName = "precip_delta.nc4")

# #
#

# x = load_cube("max_temp_delta.nc4")
#
# print(x.get_epsg_code())

# How to generate preciptation deltas
#




#
#
# ds = nc.Dataset("testtest.nc4", 'w', format='NETCDF4')
#
# # inmtialize vars by creating dimensions
# time = ds.createDimension('time', len(soyBean.get_time())) # no time var in this case
# lat = ds.createDimension('lat', soyBean.get_dims()[1])
# lon = ds.createDimension('lon', soyBean.get_dims()[0])
#
#     # create variables in the data set
# time = ds.createVariable('time', 'float64', ('time',))
# lats = ds.createVariable('lat', 'f4', ('lat',))
# lons = ds.createVariable('lon', 'f4', ('lon',))
#
#     #value.units = 'My Units'
# lons.units = "degrees_east" #cube.get_units()
# lons.standard_name = "longitude"
# lons.axis = "X"
#
# lats.units = "degrees_north" #cube.get_units()
# lats.standard_name = "latitude"
# lats.axis = "Y"
#
# ds.variables['lat'][:] = soyBean.get_lat()
# ds.variables['lon'][:] = soyBean.get_lon()
# crs = ds.createVariable('spatial_ref', 'i4')
# crs.spatial_ref = new.get_spatial_ref()
#
#
# print(new.get_UL_corner())
# print(new.get_pixel_size())
# print(new.get_dims())
#
# print(soyBean.get_dims())