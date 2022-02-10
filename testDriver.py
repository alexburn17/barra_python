#from barracuda.objects.makeObject import make_object
from barracuda.input.readData import read_data
from barracuda.scale.rasterAlign import raster_align
from barracuda.scale.rasterTrim import raster_trim
from barracuda.objects.fileObject import file_object
from osgeo import gdal
import numpy as np

# read in data set
########################################################################################################################
#paths to tif files
path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"
#path3 = "/Users/pburnham/Documents/geospatialData/dayl_1981_rescaled.nc4"

data = [path1, path2]

ds = read_data(data)

########################################################################################################################

newObj = raster_align(data=ds)
trimmed = raster_trim(newObj)

print([ds.extract_original_data()[0].GetRasterBand(1), ds.extract_original_data()[0].GetRasterBand(2)])

#vrt = gdal.BuildVRT("", ds.extract_original_data(), separate=True)

vrt = trimmed.extract_original_data()[0]
#
#
#
vrt.AddBand(gdal.GDT_Float32, ds.extract_original_data()[0].GetRasterBand(2))


x = file_object([vrt])

dsb = x.number_of_bands()
print(dsb)

dsb = ds.number_of_bands()
print(dsb)




# gdl = ds.extract_original_data()
# epsg = ds.extract_epsg_code()
# unit = ds.extract_units()
# corners = ds.upper_left_corner()
# size = ds.pixel_size()
# bands = ds.number_of_bands()
# ds.change_time(start = 0, stop = [101, 101], interval=1)
# times = ds.extract_time()
# dims = ds.get_raster_dimensions()
# ranges = ds.get_data_range()
# nodat = ds.get_nodata_value()
# #array = ds.get_raster_data()
# #arrays = ds.get_bands(min=1, max=2, rasters = [0])
# lat = ds.get_latitude()
# long = ds.get_longitude()


