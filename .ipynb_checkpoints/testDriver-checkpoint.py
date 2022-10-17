# from spacetime.input.readData import read_data
# from spacetime.scale.rasterAlign import raster_align
# from spacetime.scale.rasterTrim import raster_trim
# from spacetime.objects.fileObject import file_object
# from spacetime.operations.cubeSmasher import cube_smasher
# from spacetime.operations.makeCube import make_cube
# from spacetime.operations.loadCube import load_cube
# from spacetime.graphics.dataPlot import plot_cube
# from spacetime.operations.time import cube_time, return_time, scale_time, select_time
# import matplotlib.pyplot as plt
# from spacetime.operations.cubeToDataframe import cube_to_dataframe
# import glob
#
# from osgeo import gdal
# import numpy as np
# from datetime import datetime, timedelta
# import pandas as pd
# import netCDF4 as nc
# import xarray as xr
# import re
# from itertools import accumulate
import spacetime as sp

# read in data set
########################################################################################################################

# a list of paths to raster files
#file1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
# file2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"
#
# data = [file1, file2]

#data = ["demoData/LULC_1995.tif", "demoData/India_cropped-area_1km_2016.tif"]

data = ["/Users/pburnham/Documents/geospatialData/dayl_1981.nc4", "/Users/pburnham/Documents/geospatialData/dayl_1982.nc4"]

# read data from list of files and make a spaceTime file object
ds = sp.read_data(data)
##########################################################################

#print(ds.get_GDAL_data()[0].GetGeoTransform())

# align the rasters to the same epsg codes and grid size
newObj = raster_align(data=ds, resolution=0.08) #SRS=4326

# trim the rasters to the same greatest common bounding box
trimmed = raster_trim(newObj)


# # create spacetime time object
# #yearObj = cube_time(start="2000-12-31", length=101, scale = "month")


# make the alinged file object into a cube with a time element (writes the new file to disk)
ds = make_cube(data = trimmed, fileName = "test.nc4", organizeFiles = "filestotime", organizeBands = "bandstovar") #varNames=names #timeObj = yearObj

#print(ds.get_data_array())




#plt.imshow(ds.get_data_array()[0,:,:,0])

#plt.show()

#plot_cube(cube=ds, plot_type="timeseries")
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