from __future__ import division

from spacetimepy.input.readData import read_data
from spacetimepy.scale.rasterAlign import raster_align
from spacetimepy.scale.rasterTrim import raster_trim
from spacetimepy.objects.fileObject import file_object
from spacetimepy.operations.cubeSmasher import cube_smasher
from spacetimepy.operations.makeCube import make_cube
from spacetimepy.operations.loadCube import load_cube
from spacetimepy.graphics.dataPlot import plot_cube
from spacetimepy.output.writeCSV import write_csv
from spacetimepy.operations.time import cube_time, return_time, scale_time, select_time, expand_time
import matplotlib.pyplot as plt
from spacetimepy.operations.cubeToDataframe import cube_to_dataframe
import plotly.express as px

import psutil
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import xarray as xr
import os
import glob
import time as t
from itertools import accumulate
from datetime import datetime, timedelta


from osgeo import gdal
from osgeo import osr
import numpy as np
import netCDF4 as nc

import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

#
#
# # read in data set
# ########################################################################################################################
# future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
# future_files = sorted(glob.glob(future_path+"*.tif"))
#
# past_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
# past_files = glob.glob(past_path+"*.nc")
#
# outTimes = np.empty(shape = [20, 3])
#
# for r in range(0, outTimes.shape[0]):
#
#     print(r)
#
#     start_time = t.time()
#
#
#     # spacetime python
#     ########################################################################################################################
#
#
#     import spacetimepy as st
#
#     # load data
#     ds_future = st.read_data(future_files) # read data
#     ds_past = st.read_data(past_files) # read data
#
#     # align files
#     future = st.raster_align(data = ds_future, SRS = 4326, resolution = 0.083333333, method = "corners", ul = [-74, 48], lr = [-66, 42])
#     past = st.raster_align(data = ds_past, SRS = 4326, resolution = 0.083333333, method = "corners", ul = [-74, 48], lr = [-66, 42])
#
#     # make time vecs
#     futureTime = st.cube_time(start="2040-1-1", length=12, scale = "month") # create spacetime time object
#     pastTime = st.cube_time(start="2019-1-1", length=365, scale = "day") # create spacetime time object
#
#     # make cubes
#     future = st.make_cube(data = future, fileName = str(r) + "future_cube_.0833.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = futureTime)
#     past = st.make_cube(data = past, fileName = str(r) + "past_cube_.0833.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = pastTime)
#
#     # make future delta estimates
#     monthly_past = st.scale_time(cube = past, scale = "month", method = "mean") # calculate monthly temp
#     delta = st.cube_smasher(eq = "ft - ps", parentCube = future, ft = future, ps = monthly_past, fileName = str(r) + "delta.nc4") # create deltas
#     delta_expand = st.expand_time(cube = delta, target_time = past.get_time(), starting_scale = "month", target_scale = "day") # expand time to day level
#     future_est = st.cube_smasher(eq = "d + ps", parentCube = past, d = delta_expand, ps = past, fileName = str(r) + "future_est.nc4") # create deltas
#
#
#
#     end_time = t.time()
#     space_time = end_time - start_time
#
#
#     start_time = t.time()
#     # GDAL
#     ########################################################################################################################
#     from osgeo import gdal
#     from osgeo import osr
#     import numpy as np
#     import netCDF4 as nc
#
#     # load gdal dataset
#     clim_files = [] # list of datasets
#     for file in future_files:
#         clim_files.append(gdal.Open(file))
#
#     clim_files.append(gdal.Open(past_files[0])) # past data as last file in list
#
#     crop_bounds = [-74, 48, -66, 42]
#
#     # rescale data
#     scaled_ds = []
#     for file in clim_files:
#         scaled_ds.append(gdal.Warp('', file, targetAlignedPixels=True, format='VRT',
#         xRes=0.083333333, yRes=-0.083333333, resampleAlg="near", outputBounds=crop_bounds, cropToCutline=True))
#
#
#     # extract time, lat, lon and data for each dataset
#     # get lat and lon
#     def lat_lon_extract(data):
#         # get geotrans data
#         ulx, xpix, xskew, uly, yskew, ypix  = data.GetGeoTransform()
#         # get lat and lon vectors
#         my=np.arange(start=0, stop=data.RasterYSize)
#         mx=np.arange(start=0, stop=data.RasterXSize)
#         latVec = np.multiply(my, ypix) + uly
#         lonVec = np.multiply(mx, xpix) + ulx
#         return latVec, lonVec
#
#     lat_f, lon_f = lat_lon_extract(data = scaled_ds[0]) # FUTURE
#     lat_p, lon_p = lat_lon_extract(data = scaled_ds[-1]) # PAST
#
#     # get  future data
#     tempMat = []
#     for i in range(len(scaled_ds)-1):
#         band = scaled_ds[i].GetRasterBand(1).ReadAsArray()
#         tempMat.append(band)
#     future_dat = np.stack(tempMat, axis=2)
#
#     # get past data
#     tempMat = []
#     for i in range(scaled_ds[-1].RasterCount):
#         band = scaled_ds[-1].GetRasterBand(i+1).ReadAsArray()
#         tempMat.append(band)
#     past_dat = np.stack(tempMat, axis=2)
#
#     # setup to split array by month
#     days_of_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
#     running_month = list(accumulate(days_of_month[:-1]))
#     split_month = np.split(ary = past_dat, indices_or_sections = running_month, axis=2)
#
#     # calculate monthly averages
#     monList = []
#     for mat in split_month:
#         monList.append(mat.mean(axis=2))
#     mon_mean = np.stack(monList, axis=2)
#
#     # calculate delta
#     delta = future_dat - mon_mean
#
#     # expand delta
#     outList = []
#     for i in range(len(days_of_month)):
#         outList.append(np.tile(delta[:,:,i], (days_of_month[i], 1, 1)))
#     expanded_delta = np.moveaxis(a = np.concatenate(outList, axis = 0), source = [0, 1, 2], destination = [2, 0, 1])
#
#     # future estimate
#     future_est = past_dat + expanded_delta
#
#     # create nc4 file
#     times = np.arange(datetime(2019,1,1), datetime(2020,1,1), timedelta(days=1))
#     seconds = (times-times[0])/1e+6
#
#     ds = nc.Dataset(str(r) + "test.nc4", 'w', format='NETCDF4')
#
#     # inmtialize vars by creating dimensions
#     time = ds.createDimension('time', len(times)) # no time var in this case
#     lat = ds.createDimension('lat', len(lat_p))
#     lon = ds.createDimension('lon', len(lon_p))
#
#     # create variables in the data set
#     time = ds.createVariable('time', 'float64', ('time',))
#     lats = ds.createVariable('lat', 'f4', ('lat',))
#     lons = ds.createVariable('lon', 'f4', ('lon',))
#     value = ds.createVariable('value', 'f4', ('time', 'lon', 'lat',))
#
#     #value.units = 'My Units'
#     lons.units = "degrees_east"
#     time.units = "seconds since " + str(times[0])
#     lons.standard_name = "longitude"
#     lons.axis = "X"
#
#     lats.units = "degrees_north"
#     lats.standard_name = "latitude"
#     lats.axis = "Y"
#
#     ds.variables['lat'][:] = lat_p
#     ds.variables['lon'][:] = lon_p
#     ds.variables['value'][:] = np.moveaxis(future_est, source = [0, 1, 2], destination = [2, 1, 0])
#     ds.variables['time'][:] = seconds
#
#     crs = ds.createVariable('spatial_ref', 'i4')
#     crs.spatial_ref = scaled_ds[0].GetProjection()
#
#     end_time = t.time()
#     gdal_time = end_time - start_time
#start_time
#
#
#
#     # Rasterio
#     ############################################################
#     start_time = t.time()
#
#     import rasterio as rio
#     from rasterio.crs import CRS
#     import affine
#     from rasterio.enums import Resampling
#     from rasterio import shutil as rio_shutil
#     from rasterio.vrt import WarpedVRT
#
#     def align_and_crop(input_files):
#
#         # Destination CRS is Web Mercator
#         dst_crs = CRS.from_epsg(4326)
#
#         # These coordinates are in Web Mercator
#         dst_bounds = -74, 42, -66, 48
#
#         # target resolution
#         xres, yres = 0.083333333,  0.083333333
#
#         # Output image transform
#         left, bottom, right, top = dst_bounds
#         dst_width = (right - left) / xres
#         dst_height = (top - bottom) / yres
#
#         dst_transform = affine.Affine(xres, 0.0, left,
#                                   0.0, -yres, top)
#
#         vrt_options = {
#             'resampling': Resampling.cubic,
#             'crs': dst_crs,
#             'transform': dst_transform,
#             'height': dst_height,
#             'width': dst_width,
#         }
#
#         outList = []
#         for path in input_files:
#             with rio.open(path) as src:
#                 with WarpedVRT(src, **vrt_options) as vrt:
#
#                     # Read all data into memory.
#                     data = vrt.read()
#
#                     # Process the dataset in chunks.  Likely not very efficient.
#                     for _, window in vrt.block_windows():
#                         data = vrt.read(window=window)
#
#                     # Dump the aligned data into a new file.
#                     directory, name = os.path.split(path)
#                     outfile = os.path.join(directory, 'data/aligned-{}'.format(name))
#                     rio_shutil.copy(vrt, outfile, driver='VRT')
#
#             outList.append(data)
#
#         return outList, vrt
#
#     # run align and crop function
#     past_data, past_vrt = align_and_crop(input_files = past_files)
#     future_data, future_vrt = align_and_crop(input_files = future_files)
#
#     # stack data
#     future_data = np.squeeze(a = np.stack(future_data, axis=0))
#
#     past_dat = past_data[0]
#     future_dat = future_data
#
#     # setup to split array by month
#     days_of_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
#     running_month = list(accumulate(days_of_month[:-1]))
#     split_month = np.split(ary = past_dat, indices_or_sections = running_month, axis=0)
#
#     # calculate monthly averages
#     monList = []
#     for mat in split_month:
#         monList.append(mat.mean(axis=0))
#     mon_mean = np.stack(monList, axis=0)
#
#     # calculate delta
#     delta = future_dat - mon_mean
#
#     # expand delta
#     outList = []
#     for i in range(len(days_of_month)):
#         outList.append(np.tile(delta[i,:,:], (days_of_month[i], 1, 1)))
#
#     expanded_delta = np.concatenate(outList, axis = 0)
#
#     # future estimate
#     future_est = past_dat + expanded_delta
#
#     # write geotiff
#     new_dataset = rio.open('rasterio_out_future.tif', 'w', driver='GTiff',
#                                 height = future_est.shape[2], width = future_est.shape[1],
#                                 count=future_est.shape[0], dtype=str(future_est.dtype),
#                                 crs=future_vrt.crs,
#                                 transform=future_vrt.transform)
#
#     new_dataset.write(future_est)
#     new_dataset.close()
#
#     end_time = t.time()
#     rasterio_time = end_time - start_time
#
#     outTimes[r, 0] = space_time
#     outTimes[r, 1] = gdal_time
#     outTimes[r, 2] = rasterio_time
#
# DF = pd.DataFrame(outTimes)
# DF.to_csv("pythonTimes2.csv")
#
#
# print(DF)
#
#



# PIXEL SIZE PARAMETER SWEEP
######################################################################################################################

# the first month of the future 12x12x25
future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
firstMonth = glob.glob(future_path+"*.tif")

# create variables for loop
#pixel_size = np.linspace(start = 1, stop = .000001, num=30) # pixel sizes

pixel_size = [0.00083333333, 0.0005, 0.0001, 0.000083333333, 0.00005, 0.00001]

epsg = [4326, 4979] # EPSG codes 4979,
methods = ["near", "average", "lanczos"] # Aggregation Methods\  "average", "lanczos"
reps = 1

# storage
lnth = len(pixel_size) * len(epsg) * len(methods) * reps
storage = pd.DataFrame(columns = ["EPSG", "ALGORITHM", "PIXEL","SECONDS", "RAM", "PROGRAM"])

counter = 0

# different EPSG, different pixels different aggregations
for pixel in pixel_size:
    for code in epsg:
        for alg in methods:
            for r in range(0, reps):
                print(counter)
                print(pixel)
                counter = counter + 1



                file_name = "data/" + "pixel_" + str(pixel) + "_" + alg + "_" + str(code) + str(r) + ".nc4"

                tic = t.perf_counter()

                  # Spacetime
#                 first = read_data([firstMonth[0]])
#                 first = raster_align(data = first, SRS = code, resolution = pixel, algorithm = alg)
#                 first = raster_trim(first, method = "corners", ul = [-74, 48], lr = [-66, 42])
#                 dateTimes = cube_time(start = "2040-1-1", length = 1, scale = "month") # create spacetime time object
#                 make_cube(data = first, fileName = file_name, organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = dateTimes)
                # load gdal dataset
                clim_files = [] # list of datasets
                for file in firstMonth:
                    clim_files.append(gdal.Open(file))
                soft = "GDAL"
                clim_files = [clim_files[0]]
                crop_bounds = [-74, 42, -66, 48]

                # rescale data
                pixel_ds = []
                for file in clim_files:

                    SRS_code = "EPSG:" + str(code)
                    pixel_ds.append(gdal.Warp(file_name, file, targetAlignedPixels=True, format='VRT', dstSRS=SRS_code,
                    xRes=pixel, yRes=-pixel, resampleAlg=alg, outputBounds=crop_bounds, cropToCutline=True))



                # extract time, lat, lon and data for each dataset
                # get lat and lon
                def lat_lon_extract(data):
                    # get geotrans data
                    ulx, xpix, xskew, uly, yskew, ypix  = data.GetGeoTransform()
                    # get lat and lon vectors
                    my=np.arange(start=0, stop=data.RasterYSize)
                    mx=np.arange(start=0, stop=data.RasterXSize)
                    latVec = np.multiply(my, ypix) + uly
                    lonVec = np.multiply(mx, xpix) + ulx
                    return latVec, lonVec

                lat_f, lon_f = lat_lon_extract(data = pixel_ds[0]) # FUTURE
                lat_p, lon_p = lat_lon_extract(data = pixel_ds[-1]) # PAST

                mat = pixel_ds[0].ReadAsArray()


                toc = t.perf_counter()
                sec = toc-tic

                RAM = psutil.virtual_memory().available / (1024.0 ** 3)


                storage = storage.append({"EPSG":code, "ALGORITHM":alg, "PIXEL":pixel, "SECONDS":sec, "RAM":RAM, "PROGRAM":soft}, ignore_index = True)
                storage.to_csv('data/memReps8test.csv')
                os.remove(file_name)


storage.to_csv('memRepsFinal8test.csv')






# first = read_data([future_files[0]])
# first = raster_align(data = first, SRS = 4326, resolution = 0.4)
# preTime = cube_time(start="2019-1-1", length=1, scale = "day") # create spacetime time object
#pre = make_cube(data = first, fileName = "pre_4.nc4", organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = preTime)

# pre = load_cube("pre_4.nc4") # read cube back in
# cropped = load_cube("future_cube_.0833.nc4")
# future_est = load_cube("future_est.nc4")
# delta = load_cube("delta.nc4")
#
# write_csv(cube=cropped, file_name="cropped.csv")
# write_csv(cube=delta, file_name="delta.csv")
# write_csv(cube=future_est, file_name="future_est.csv")