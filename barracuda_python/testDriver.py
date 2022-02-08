from readData import *
from makeObject import *


# read in data set
########################################################################################################################
#paths to tif files
path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"
#path3 = "/Users/pburnham/Documents/geospatialData/dayl_1981_rescaled.nc4"

data = [path2, path2]

ds = read_data(data)
########################################################################################################################


gdl = ds.extract_original_data()


newObj = make_object(gdl)


#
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