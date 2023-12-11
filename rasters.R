library("raster")
library("ncdf4")
library("terra")


# read in data set
##########################################################################################################
setwd("/Users/pburnham/Documents/GitHub/barra_python")

future_path <- "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
future_files <- list.files(path = future_path, pattern = "*.tif", full.names = FALSE, ignore.case = FALSE)
future_files <- paste0(future_path, future_files)

past_path <- "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
past_files <- list.files(path = past_path, pattern = "*.nc", full.names = FALSE, ignore.case = FALSE)
past_files <- paste0(past_path, past_files)



################################################################################
# RASTER

future <- raster(future_files[1])
past <- raster(past_files[1])



crs(future) <- CRS('+init=EPSG:4326')
crs(past) <- CRS('+init=EPSG:4326')

################################################################################
# TERRA


# stack rasters
futRast <- rast(future_files)
pastRast <- rast(past_files)




################################################################################
# STARS



################################################################################
# SPACETIME