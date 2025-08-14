# from __future__ import division
#
# from spacetimepy.input.readData import read_data
# from spacetimepy.scale.rasterAlign import raster_align
# from spacetimepy.scale.rasterTrim import raster_trim
# from spacetimepy.objects.fileObject import file_object
# from spacetimepy.operations.cubeSmasher import cube_smasher
# from spacetimepy.operations.makeCube import make_cube
# from spacetimepy.operations.loadCube import load_cube
# from spacetimepy.graphics.dataPlot import plot_cube
# from spacetimepy.output.writeCSV import write_csv
# from spacetimepy.operations.time import cube_time, return_time, scale_time, select_time, expand_time
# import matplotlib.pyplot as plt
# from spacetimepy.operations.cubeToDataframe import cube_to_dataframe
# import plotly.express as px
#
# import psutil
# import numpy as np
# from datetime import datetime, timedelta
# import pandas as pd
# import xarray as xr
# import os
# import glob
# import time as t
# from itertools import accumulate
# from datetime import datetime, timedelta
#
# import warnings
# warnings.simplefilter(action='ignore', category=FutureWarning)
#
#
#
# # read in data set
# ########################################################################################################################
# future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
# future_files = sorted(glob.glob(future_path+"*.tif"))
#
# past_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
# past_files = glob.glob(past_path+"*.nc")
#
#
# # GDAL
# ########################################################################################################################
# from osgeo import gdal
# from osgeo import osr
# import numpy as np
# import netCDF4 as nc
#
# # load gdal dataset
# clim_files = [] # list of datasets
# for file in future_files:
#     clim_files.append(gdal.Open(file))
#
# clim_files.append(gdal.Open(past_files[0])) # past data as last file in list
#




#
# start_time = t.time()
#
# crop_bounds = [-74, 48, -66, 42]
#
# # rescale data
# pixel_ds = []
# for file in clim_files:
#     pixel_ds.append(gdal.Warp('', file, targetAlignedPixels=True, format='VRT',
#     xRes=0.083333333, yRes=-0.083333333, resampleAlg="near", outputBounds=crop_bounds, cropToCutline=True))
#
#
#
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
# lat_f, lon_f = lat_lon_extract(data = pixel_ds[0]) # FUTURE
# lat_p, lon_p = lat_lon_extract(data = pixel_ds[-1]) # PAST
#
#
# # get  future data
# tempMat = []
# for i in range(len(pixel_ds)-1):
#     band = pixel_ds[i].GetRasterBand(1).ReadAsArray()
#     tempMat.append(band)
# future_dat = np.stack(tempMat, axis=2)
#
# # get past data
# tempMat = []
# for i in range(pixel_ds[-1].RasterCount):
#     band = pixel_ds[-1].GetRasterBand(i+1).ReadAsArray()
#     tempMat.append(band)
# past_dat = np.stack(tempMat, axis=2)
#
#
#
#
# end_time = t.time()
# st = end_time - start_time
# print("New:", st)
#


# load data
#ds_future = read_data(future_files) # read data


# align files
#future = raster_align(data = ds_future, SRS = 4326, resolution = 0.083333333, method = "corners", ul = [-74, 48], lr = [-66, 42])

# x = np.asarray(future.get_data_array()[0])
# x = x[:,:,0]
# print(future.get_pixel_size()[0])

# make cubes
#future = make_cube(data = future, fileName = "future_cube_test.nc4", organizeFiles = "filestotime", organizeBands = "bandstovar")


# plt.imshow(x) # plotting by columns
# plt.show()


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


from osgeo import gdal
from osgeo import osr


# read in data set
########################################################################################################################
future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
future_files = sorted(glob.glob(future_path+"*.tif"))

past_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
past_files = glob.glob(past_path+"*.nc")

start_time = t.time()


# load data
#ds_future = read_data(future_files) # read data
ds_past = read_data(past_files) # read data

# align files
#future = raster_align(data = ds_future, SRS = 4326, resolution = 0.083333333, method = "corners", ul = [-74, 48], lr = [-66, 42])
past = raster_align(data = ds_past, SRS = 4326, resolution = 0.083333333, method = "corners", ul = [-74, 48], lr = [-66, 42])

# make time vecs
#futureTime = cube_time(start="2040-1-1", length=1, scale = "month") # create spacetime time object
pastTime = cube_time(start="2019-1-1", length=365, scale = "day") # create spacetime time object


# make cubes
#future = make_cube(data = future, fileName = "test1.nc4", organizeFiles = "filestovar", organizeBands = "bandstotime", timeObj = futureTime)
past = make_cube(data = past, fileName = "test2.nc4", organizeFiles = "filestovar", organizeBands = "bandstotime", timeObj = pastTime)

print(past.get_data_array())

# need to fix shape issues with other organizations

end_time = t.time()
space_time = end_time - start_time
print("Spacetime: " , space_time)



#
#
#
#
# # GDAL
# ########################################################################################################################
# from osgeo import gdal
# from osgeo import osr
# import numpy as np
# import netCDF4 as nc
#
# # load gdal dataset
# clim_files = [] # list of datasets
# for file in future_files:
#     clim_files.append(gdal.Open(file))
#
# clim_files.append(gdal.Open(past_files[0])) # past data as last file in list
#
# start_time = t.time()
#
# crop_bounds = [-74, 42, -66, 48]
#
# # rescale data
# pixel_ds = []
# for file in clim_files:
#     pixel_ds.append(gdal.Warp('', file, targetAlignedPixels=True, format='VRT', dstSRS="EPSG:4326",
#     xRes=0.083333333, yRes=-0.083333333, resampleAlg="near", outputBounds=crop_bounds, cropToCutline=True))
#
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
# lat_f, lon_f = lat_lon_extract(data = pixel_ds[0]) # FUTURE
# lat_p, lon_p = lat_lon_extract(data = pixel_ds[-1]) # PAST
#
#
# # get  future data
# tempMat = []
# for i in range(len(pixel_ds)-1):
#     band = pixel_ds[i].ReadAsArray()
#     tempMat.append(band)
# future_dat = np.stack(tempMat, axis=2)
#
# #get past data
# past_dat = np.transpose(pixel_ds[-1].ReadAsArray(), (1,2,0))
#
# end_time = t.time()
# st = end_time - start_time
# print("GDAL:", st)
#
