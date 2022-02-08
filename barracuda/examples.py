import glob
import re
import numpy as np
import matplotlib.pyplot as plt
import netCDF4 as nc
from rasterAlign import *
from rasterTrim import *
from getCoords import *
from cuberator import *
from cubeSmasher import *
from trimMultiBand import *
import time
from osgeo import gdal


#######################################################################################################################
# operations on cubes

########################################################
# basic math on arrays
########################################################

# # 2x2x2 array of threes
# arr = np.full((2,2,2), 3)
# # 2x2 matrix of twos
# mat = np.full((2,2,2), 2)
#
# y, coords = cube_smasher(eq= "(a * b)", a=arr, b=mat)
# print(y)

########################################################
# passing arrays into other functions
########################################################
#
# # create some 3d arrays
# arr = np.full((10,10,10), 3)
# arr1 = np.full((10,10,10), 5)
# arr2 = np.full((10,10,10), 2)
#
# # call cube smasher with the mean function
# y, coords = cube_smasher(np.mean, a=[arr, arr1, arr2], axis = 0)
#
# print(y[1,:,:])


########################################################
# passing netCDF files in to cube smasher and resize to common dims
########################################################

#paths to tif files
path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"

# read them in to check their dimensions:
ds1km = gdal.Open(path1)
ds10km = gdal.Open(path2)

# extract t=1 array
ds10kmArr = ds10km.GetRasterBand(1).ReadAsArray().astype('float')
ds1kmArr = ds1km.GetRasterBand(1).ReadAsArray().astype('float')

# check their dimensions





print("1km Grid Raster Dimensions:",  "y =", ds1km.RasterXSize, "x =", ds1km.RasterYSize)
print("10km Grid Raster Dimensions:",  "y =", ds10km.RasterXSize, "x =", ds10km.RasterYSize)











# mathmatical operations on two netCDF files
y, coords = cube_smasher(eq = "a + b ** c", a=path1, b=path2, c = 5, fromFiles = True)

# check the math
print("Final Dimensions of Product:", "y =", y.shape[3], "x =", y.shape[2])
print("Mean of Original Raster:", np.mean(ds10kmArr[ds10kmArr > 0]),", " ,"Mean of Final Raster:", np.nanmean(y[0,0,:,:]))
print("(53515.8 + 53515.8) ^ 5 = ", (53515.8 + 53515.8) ** 5)






# # pass a function with paramerers and cube paths to the cube smasher
# y, coords = cube_smasher(function=np.nanmean, a=[path1, path2], axis = 0, fromFiles = True)
#
# print("Final Dimensions of Product:", "y =", y.shape[2], "x =", y.shape[1])
#
#








