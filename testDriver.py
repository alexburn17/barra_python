#from barracuda.objects.makeObject import make_object
from barracuda.input.readData import read_data
from barracuda.scale.rasterAlign import raster_align
from barracuda.scale.rasterTrim import raster_trim
from barracuda.objects.fileObject import file_object
from barracuda.operations.makeCube import make_cube
from osgeo import gdal
import numpy as np

# read in data set
########################################################################################################################
#paths to tif files
path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"
#path3 = "/Users/pburnham/Documents/geospatialData/dayl_1981_rescaled.nc4"

data = [path2, path2]

ds = read_data(data)

########################################################################################################################



newObj = raster_align(data=ds)
trimmed = raster_trim(newObj)

#image = trimmed.get_raster_data()[0][:,:,0]

#image = trimmed.extract_original_data()[1].GetRasterBand(1).ReadAsArray()

#print(trimmed.upper_left_corner())
#print(trimmed.get_longitude()[0])

ds = make_cube(data = trimmed, variables=["population"], cubePerVar=False, fileName = "test.nc4")



image = ds.get_raster_data()[:,:,0]

from matplotlib import pyplot

pyplot.imshow(image)

pyplot.show()

#print(ds.extract_units())

# print(ds.get_nodata_value())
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


