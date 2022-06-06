from barracuda.input.readData import read_data
from barracuda.scale.rasterAlign import raster_align
from barracuda.scale.rasterTrim import raster_trim
from barracuda.objects.fileObject import file_object
from barracuda.operations.cubeSmasher import cube_smasher
from barracuda.operations.makeCube import make_cube
from barracuda.operations.loadCube import load_cube
from barracuda.graphics.dataPlot import plot_cube
from barracuda.operations.time import cube_time, return_time, scale_time, select_time
import matplotlib.pyplot as plt
from barracuda.operations.cubeToDataframe import cube_to_dataframe
import glob

from osgeo import gdal
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import netCDF4 as nc
import xarray as xr
import re

# read in data set
########################################################################################################################
# a list of paths to raster files
file1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
file2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"

data = ['/Users/pburnham/Documents/GitHub/barra_python/sample.tif', '/Users/pburnham/Documents/GitHub/barra_python/sample.tif']

#data = [file2, file2]

# read data from list of files and make a spaceTime file object
ds = read_data(data)

##########################################################################

# align the rasters to the same epsg codes and grid size
#newObj = raster_align(data=ds)

# trim the rasters to the same greatest common bounding box
#trimmed = raster_trim(newObj)

# create spacetime time object
#yearObj = cube_time(start="2000", length=202, scale = "day")

# make the alinged file object into a cube with a time element (writes the new file to disk)
ds = make_cube(data = ds, fileName = "test1.nc4", organizeFiles = "stack", organizeBands="bandstotime") # timeObj = yearObj

# print(ds.get_raster_data())
# print(ds.extract_epsg_code())

# plt.imshow(ds.get_raster_data()[:,:,0])
# plt.show()

# scale time does basic temporal summary (here we are doing monthly means)
#x = scale_time(cube=ds, scale="month", method="mean")

# selects ranges of time and/or slices at different scales
# here we extract aprils between '2000-02-29' and '2000-04-30'
#y = select_time(cube=x, range=['2000-02-29', '2000-04-30'], scale = "month", element=4)

# cube smasher does mathmatical/function operations on a cube or cubes (times 5)
#answer = cube_smasher(eq = "a * c", a = y, c = 5, parentCube = y)

# plot the cube and output the data set in dataframe format that made the plot
#t=plot_cube(cube=ds, variable="B", type="space", summary = "max", showPlot = True)

# convert a cube into a dataframe
#df = cube_to_dataframe(cube=x)

# write out our final cube as a .cd4 file
#ds = make_cube(data = x, fileName = "testCube.nc4")

# pull in the file name of our newly created cube
#newCube = "/Users/pburnham/Documents/GitHub/barra_python/testCube.nc4"

# load the cube object back in
#ds = load_cube(file = newCube)




































# read in data set
########################################################################################################################
# a list of paths to raster files
# path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
# path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"


#data = glob.glob('/Users/pburnham/Documents/geospatialData/kestrel/*.tif')
#data.sort(key=lambda f: int(re.sub('\D', '', f)))
#
#
# path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/N0.tif"
# path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Kts.tif"
# data = [path2, path2]
#
#
# # read data from list of files and make a spaceTime file object
# ds = read_data(data)
#
#
# ########################################################################################################################
# # align the rasters to the same epsg codes and grid size
# newObj = raster_align(data=ds)
#
# print(newObj.get_raster_data()[0].shape)

# trim the rasters to the same greatest common bounding box
#trimmed = raster_trim(newObj)

# create spacetime time object
#yearObj = cube_time(start="1980", length=28, scale = "year", skips = 1)

# make the aligned file object into a cube with a time element (writes the new file to disk)
#ds = make_cube(data = trimmed, fileName = "kestrel.nc4", organizeFiles = "stack", timeObj = yearObj)

#print(ds.get_raster_data())

#newCube = "/Users/pburnham/Documents/GitHub/barra_python/kestrel.nc4"
#ds = load_cube(file = newCube)


#
# # scale time does basic temporal summary (here we are doing monthly means)
# x = scale_time(cube=ds, scale="month", method="mean")
#
# # select time selects ranges of time and/or slices at different scales (here we extract aprils between '2000-02-29' and '2000-04-30')
# y = select_time(cube=x, range=['2000-02-29', '2000-04-30'], scale = "month", element=4)
#
# # cube smasher does mathmatical/function operations on a cube or cubes (multiply all values by a scalar value, 5)
# answer = cube_smasher(eq = "a * c", a = y, c = 5, parentCube = y)
#
# # plot the cube and output the data set in dataframe format that made the plot
#t=plot_cube(cube=ds, type="space", summary = "mean", showPlot = False) # variable="B"


#
# # convert a cube into a dataframe
# df = cube_to_dataframe(cube=x)
#
# # write out our final cube as a .cd4 file
# ds = make_cube(data = x, fileName = "testCube.nc4")
#
# # pull in the file name of our newly created cube
# newCube = "/Users/pburnham/Documents/GitHub/barra_python/testCube.nc4"
#
# # load the cube object back in
# ds = load_cube(file = newCube)









