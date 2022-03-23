from barracuda.input.readData import read_data
from barracuda.scale.rasterAlign import raster_align
from barracuda.scale.rasterTrim import raster_trim
from barracuda.objects.fileObject import file_object
from barracuda.operations.makeCube import make_cube
from osgeo import gdal
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import netCDF4 as nc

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




# helper functions
########################################################################################################################
def cube_time(start=None, length=None, resolution=None):

    if resolution == "year":

        dates = pd.date_range(start, periods=length, freq="Y").astype(str)
        #dates = nc.chartostring(dates)

    if resolution == "month":

        dates = pd.date_range(start, periods=length, freq="M").tolist()

    if resolution == "day":

        dates = pd.date_range(start, periods=length, freq="D").tolist()

    return dates
########################################################################################################################



# create time object
yearObj = cube_time(start="2000", length=202, resolution="year")

print(type(yearObj[0]))

# make into a data cube
ds = make_cube(data = trimmed, fileName = "test.nc4", organizeFiles = "stack", varNames = ["SpA","SpB"], timeObj = yearObj)

x = ds.extract_original_data()

print(x.variables["time"][:])#[...].tobytes().decode())


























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


