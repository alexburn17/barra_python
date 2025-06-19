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
past_files <- list(paste0(past_path, past_files))


#future_files <- "/Users/pburnham/Documents/geospatialData/LULC_1995.tif"
#past_files <- "/Users/pburnham/Documents/geospatialData/India_cropped-area_1km_2016.tif"

################################################################################
# RASTER

future <- raster(future_files[1])
past <- raster(past_files[1])



crs(future) <- CRS('+init=EPSG:4326')
crs(past) <- CRS('+init=EPSG:4326')

################################################################################
# TERRA

start.time <- Sys.time()

# stack rasters
futRast <- rast(future_files)
pastRast <- rast(past_files[[1]])


ll <- cbind(c(-75,-65), c(41, 49)) 
xy <- project(x = ll, from = "epsg:4326", to = "+proj=lcc +lat_0=42.5 +lon_0=-100 +lat_1=25 +lat_2=60 +x_0=0 +y_0=0 +ellps=WGS84 +units=m +no_defs") 


crpll <- ext(ll[1,1], ll[2,1], ll[1,2], ll[2,2])
crpxy <- ext(xy[1,1], xy[2,1], xy[1,2], xy[2,2])
crp_final <- ext(ll[1,1]+1, ll[2,1]-1, ll[1,2]+1, ll[2,2]-1)

f_crp <- crop(x=futRast, y=crpll, ext = T)
p_crp <- crop(x=pastRast, y=crpxy,  ext = T)


f_crp
p_crp

# re project and align rasters
p <- project(x = p_crp, y = "epsg:4326", method = "near", mask=FALSE, align=TRUE, res=0.008333, 
        origin=NULL, threads=TRUE, filename="")

f <- project(x = f_crp, y = "epsg:4326", method = "near", mask=FALSE, align=TRUE, res=0.008333, 
             origin=NULL, threads=TRUE, filename="")


f_new <- crop(x=f, y=crp_final, ext = T)
p_new <- crop(x=p, y=crp_final,  ext = T)


# pull data out
dimf <- dim(f_new)
arr_f <- array(data = values(f_new), dim = dimf)

dimp <- dim(p_new)
arr_p <- array(data = values(p_new), dim = dimp)


#terra::plot(f_new)

end.time <- Sys.time()
time.taken <- end.time - start.time
time.taken

################################################################################
# STARS




################################################################################
# SPACETIME
library(devtools)

install_github("alexburn17/spacetime_R") # install spacetime

library(spacetime)

start.time <- Sys.time()

# load file object
ds_future <- read_data(future_files) # read data
ds_past <- read_data(past_files) # read data


# trim files
future <- raster_trim(ds_future, method = "corners", ul = c(-74, 48), lr = c(-66, 42))
past <- raster_trim(ds_past, method = "corners", ul = c(1977254.17762136, 1197113.74904123), lr = c(2382547.71403803, 139623.662766466))


# align files
future <- raster_align(data = future, SRS = 4326, resolution = 0.0083333333)
past <- raster_align(data = past, SRS = 4326, resolution = 0.0083333333)



# create time objects
futureTime <- cube_time(start="2040-1-1", length=12, scale = "month") # create spacetime time object
pastTime <- cube_time(start="2019-1-1", length=365, scale = "day") # create spacetime time object

# make cubes
future <- make_cube(data = future, fileName = "rr_future_cube_.0833.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = futureTime)
past <- make_cube(data = past, fileName = "rr_past_cube_.0833.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = pastTime)

# create future estimate dataset
monthly_past <- scale_time(cube = past, scale = "month", method = "mean") # calculate monthly temp
delta <- cube_smasher(eq = "ft - ps", parentCube = future, ft = future, ps = monthly_past, fileName = "r_delta.nc4") # create deltas
delta_expand <- expand_time(cube = delta, target_time = past, starting_scale = "month", target_scale = "day") # expand time to day level
future_est <- cube_smasher(eq = "d + ps", parentCube = past, d = delta_expand, ps = past, fileName = "r_future_est.nc4") # create estimate

end.time <- Sys.time()
time.taken <- end.time - start.time
time.taken
