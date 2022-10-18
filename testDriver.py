from spacetime.input.readData import read_data
from spacetime.scale.rasterAlign import raster_align
from spacetime.scale.rasterTrim import raster_trim
from spacetime.objects.fileObject import file_object
from spacetime.operations.cubeSmasher import cube_smasher
from spacetime.operations.makeCube import make_cube
from spacetime.operations.loadCube import load_cube
from spacetime.graphics.dataPlot import plot_cube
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


# read in data set
########################################################################################################################

#tracemalloc.start()

# a list of paths to raster files
file1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
file2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"
file3 = "/Users/pburnham/Documents/geospatialData/LULC_1985.tif"

data = [file3, file3]

# read data from list of files and make a spaceTime file object
ds = read_data(data)
##########################################################################

# align the rasters to the same epsg codes and grid size
newObj = raster_align(data=ds) #SRS=4326 resolution = 0.08

# trim the rasters to the same greatest common bounding box
trimmed = raster_trim(newObj)

# # create spacetime time object
#yearObj = cube_time(start="2000-12-31", length=202, scale = "month")

# make the alinged file object into a cube with a time element (writes the new file to disk)
ds = make_cube(data = trimmed, fileName = "test1.nc4", organizeFiles = "filestovar", organizeBands = "bandstotime") #varNames=names #timeObj = yearObj





# import time
# start = time.time()
#
# ds.get_data_array()
#
# end = time.time()
# print(end - start)


#x = load_cube("test1.nc4")

#print(x.get_file_size())

#ds.get_data_array()






# print(tracemalloc.get_traced_memory())
#
# tracemalloc.stop()




# import time
# start = time.time()
#
#
# end = time.time()
# print(end - start)













#plt.imshow(ds.get_data_array()[0,:,:,0])

#plt.show()

#plot_cube(cube=ds, plot_type="space")
#
# # print(ds.get_GDAL_data())


########################################################################
# Test Methods for Spacetime Objects
########################################################################
# print(ds.get_GDAL_data())
# print(ds.get_units())
# print(ds.get_band_number())
# print(ds.get_time())
# print(ds.get_dims())
# print(ds.get_lat())
# print(ds.get_lon())
# print(ds.get_UL_corner())
# print(ds.get_pixel_size())
# print(ds.get_nodata_value())
# print(ds.get_epsg_code())
# print(ds.get_spatial_ref())
# print(ds.get_data_array())