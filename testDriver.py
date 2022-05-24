from barracuda.input.readData import read_data
from barracuda.scale.rasterAlign import raster_align
from barracuda.scale.rasterTrim import raster_trim
from barracuda.objects.fileObject import file_object
from barracuda.operations.cubeSmasher import cube_smasher
from barracuda.operations.makeCube import make_cube
from barracuda.graphics.dataPlot import plotter
from barracuda.operations.time import cube_time, return_time, scale_time, select_time
import matplotlib.pyplot as plt

from osgeo import gdal
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import netCDF4 as nc
import xarray as xr

# read in data set
########################################################################################################################
#paths to tif files
path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"

# make list of files
data = [path2, path2]

# read data from list of files
ds = read_data(data)

########################################################################################################################

# trim and aling file object
newObj = raster_align(data=ds)
trimmed = raster_trim(newObj)

# create time object
yearObj = cube_time(start="2000", length=101, scale = "day")

# make into a data cube
ds = make_cube(data = trimmed, fileName = "test.nc4", organizeFiles = "filestovar", timeObj = yearObj)

x = scale_time(cube=ds, scale="month", method="mean")

y = select_time(cube=x, range=['2000-02-29', '2000-04-30'], scale = "month", element=4) #

<<<<<<< Updated upstream
answer = cube_smasher(eq = "a * c", a = y, c = 5, parentCube = y)
=======
#ds = make_cube(data = answer, fileName = "testCube.nc4")
>>>>>>> Stashed changes

print(plotter(answer))

#ds = make_cube(data = answer, fileName = "testCube.nc4")





























#print(ds.extract_original_data())

#print(ds.pixel_size())


#print(ds.extract_units())
#
# gdl = ds.extract_original_data()
#
# print(gdl)
#
# gdl.GetRasterBand(1).ReadAsArray()
#print(ds.get_longitude()[4])


# gdl = ds.extract_original_data()
# epsg = ds.extract_epsg_code()
# unit = ds.extract_units()
#corners = ds.upper_left_corner()
#print(corners)
# size = ds.pixel_size()
# bands = ds.number_of_bands()
# ds.change_time(start = 0, stop = [101, 101], interval=1)
# times = ds.extract_time()
#dims = ds.get_raster_dimensions()
# ranges = ds.get_data_range()
# nodat = ds.get_nodata_value()
#array = ds.get_raster_data()



# #arrays = ds.get_bands(min=1, max=2, rasters = [0])
# lat = ds.get_latitude()
# long = ds.get_longitude()


