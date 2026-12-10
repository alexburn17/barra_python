########################################################################################################################
# Spacetime computational benchmark
# Climate delta-method case study
# P. Alexander Burnham
# 10 December 2026
#
# This script compares the computational performance of Spacetime,
# GDAL, and Rasterio for a climate delta-method workflow.
#
# Benchmark specifications:
#   - Replicates: 30 per library per machine
#   - Execution order: randomized within replicates
#   - Target CRS: EPSG:4326
#   - Spatial resolution: 1/12 degree
#   - Spatial extent: -74, 42, -66, 48
#   - Resampling algorithm: nearest neighbor
#   - Historical input: 365 daily time steps (2019)
#   - Future input: 12 monthly time steps
#   - Output format: NetCDF4
#   - Output data type: Float32
#
# Timing intervals:
#   1. Input preparation and spatial alignment
#   2. Monthly delta calculation
#   3. Final daily estimate calculation and output writing
#
# Total execution time is calculated as the sum of the three stages.
#
# GDAL and Rasterio use streamlined implementations that retain
# intermediate arrays in memory. Spacetime uses its native
# cube-based workflow, including intermediate cube creation.
#
# Final numerical outputs are compared outside the timed sections.
# Execution times are stored in long-format CSV files.
#
# Hardware specifications, software versions, and complete Conda
# environments for both computing systems are documented in:
#
#   reproducibility/mac_studio/
#   reproducibility/macbook_pro/
#
# See README.md for environment reconstruction, input data
# acquisition, and manuscript figure reproduction instructions.
########################################################################################################################


from __future__ import division

# from spacetimepy.input.readData import read_data
# from spacetimepy.scale.rasterAlign import raster_align
# from spacetimepy.scale.rasterTrim import raster_trim
# from spacetimepy.objects.fileObject import file_object
# from spacetimepy.operations.cubeSmasher import cube_smasher
# from spacetimepy.operations.makeCube import make_cube
# from spacetimepy.operations.loadCube import load_cube
# from spacetimepy.graphics.dataPlot import plot_cube
# from spacetimepy.output.writeCSV import write_csv
# from spacetimepy.operations.time import cube_time, return_time, scale_time, select_time, expand_time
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
import spacetimepy as st

from osgeo import gdal
from osgeo import osr
import numpy as np
import netCDF4 as nc

import rasterio as rio
from rasterio.crs import CRS
import affine
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
import tempfile
from importlib.metadata import version
from itertools import permutations

import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

# read in data set
########################################################################################################################
future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
future_files = sorted(glob.glob(future_path+"*.tif"))

past_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"
past_files = sorted(glob.glob(past_path+"*.nc"))

# benchmark settings
assert len(future_files) == 12, "Expected 12 future monthly rasters"
assert len(past_files) == 1, "Expected one historical NetCDF with 365 bands"

resolution = 1/12
noneVal = -9999
crop_bounds = [-74, 42, -66, 48]

# Use a new writable directory for each run to avoid open-file conflicts.
output_parent = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if not os.access(output_parent, os.W_OK):
    output_parent = os.path.expanduser("~")
output_dir = tempfile.mkdtemp(prefix="delta_benchmark_streamlined_", dir=output_parent)
print("Output directory:", output_dir)
print("Benchmark: streamlined GDAL and Rasterio (final output only)")

# Streamlined benchmark: Spacetime uses its normal four-file workflow;
# GDAL and Rasterio keep intermediates in memory and write only the final cube.

# Stage 1: read, align and prepare input cubes (including Spacetime's input cube writes).
# Stage 2: monthly means and deltas (including Spacetime's delta write and expansion).
# Stage 3: final daily estimate, final output write and dataset cleanup.
# Spacetime combines computation and writing, so these are workflow stages,
# not isolated measurements of disk I/O or raster warping.
stages = ["input_prep", "monthly_delta", "final_estimate_write", "total"]
names = ["Spacetime", "GDAL", "Rasterio"]
n_reps = 20 # change 20 to 2 for a quick test
time_columns = ["replicate", "library", "stage", "seconds"]
outTimes = []

print("Spacetime:", version("spacetimepy"))
print("GDAL:", gdal.VersionInfo("--version"))
print("Rasterio:", rio.__version__, "(GDAL", rio.__gdal_version__ + ")")
print("NumPy:", np.__version__)
print("Future files (assumed January to December):", [os.path.basename(path) for path in future_files])

# Report source encoding; no unit conversion is assumed in the original workflow.
for path in (past_files[0], future_files[0]):
    source = gdal.Open(path)
    assert source is not None, path
    band = source.GetRasterBand(1)
    assert band is not None, path
    print(os.path.basename(path), "units:", band.GetUnitType(), "scale:", band.GetScale(), "offset:", band.GetOffset())
    band = None
    source = None


def output_path(r, library, name):
    return os.path.join(output_dir, str(r) + "_" + library + "_" + name + ".nc4")


# Write the same NetCDF format for GDAL and Rasterio as Spacetime.
def write_cube(fileName, data, latVec, lonVec, dates, projection):

    with nc.Dataset(fileName, 'w', format='NETCDF4') as ds:
        time = ds.createDimension('time', len(dates))
        lat = ds.createDimension('lat', len(latVec))
        lon = ds.createDimension('lon', len(lonVec))

        time = ds.createVariable('time', 'float64', ('time',))
        lats = ds.createVariable('lat', 'f4', ('lat',))
        lons = ds.createVariable('lon', 'f4', ('lon',))
        value = ds.createVariable('value', 'f4', ('time', 'lat', 'lon'))

        lons.units = "degrees_east"
        lons.standard_name = "longitude"
        lons.axis = "X"

        lats.units = "degrees_north"
        lats.standard_name = "latitude"
        lats.axis = "Y"

        dates = pd.DatetimeIndex(dates)
        time.units = "seconds since " + str(dates[0])
        value.code = "EPSG:4326"
        value.missing = noneVal

        ds.variables['lat'][:] = latVec
        ds.variables['lon'][:] = lonVec
        ds.variables['value'][:] = data
        ds.variables['time'][:] = (dates - dates[0]).total_seconds().to_numpy()

        crs = ds.createVariable('spatial_ref', 'i4')
        crs.spatial_ref = projection


def run_spacetime(r):
    # spacetime python
    ########################################################################################################################


    start_time = t.perf_counter()

    # load data
    ds_future = st.read_data(future_files) # read data
    ds_past = st.read_data(past_files) # read data

    # align files
    future = st.raster_align(data = ds_future, SRS = 4326, resolution = resolution, noneVal = noneVal, algorithm = "near", method = "corners", ul = [-74, 48], lr = [-66, 42])
    past = st.raster_align(data = ds_past, SRS = 4326, resolution = resolution, noneVal = noneVal, algorithm = "near", method = "corners", ul = [-74, 48], lr = [-66, 42])

    # make time vecs
    futureTime = st.cube_time(start="2040-1-1", length=12, scale = "month") # create spacetime time object
    pastTime = st.cube_time(start="2019-1-1", length=365, scale = "day") # create spacetime time object

    # make cubes
    future = st.make_cube(data = future, fileName = output_path(r, "spacetime", "future"), organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = futureTime)
    past = st.make_cube(data = past, fileName = output_path(r, "spacetime", "past"), organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = pastTime)

    input_end = t.perf_counter()

    # make future delta estimates
    monthly_past = st.scale_time(cube = past, scale = "month", method = "mean") # calculate monthly temp
    delta = st.cube_smasher(eq = "np.where((ft == nd) | ~np.isfinite(ft) | (ps == nd) | ~np.isfinite(ps), nd, ft - ps)", parentCube = future, ft = future, ps = monthly_past, np = np, nd = noneVal, fileName = output_path(r, "spacetime", "delta")) # create deltas
    delta_expand = st.expand_time(cube = delta, target_time = past.get_time(), starting_scale = "month", target_scale = "day") # expand time to day level
    delta_end = t.perf_counter()

    future_est = st.cube_smasher(eq = "np.where((d == nd) | ~np.isfinite(d) | (ps == nd) | ~np.isfinite(ps), nd, d + ps)", parentCube = past, d = delta_expand, ps = past, np = np, nd = noneVal, fileName = output_path(r, "spacetime", "future_est")) # create deltas



    # close all NetCDF files before stopping the timer
    for cube in (future, past, delta, future_est):
        cube.get_GDAL_data().close()
    ds_future = ds_past = None

    end_time = t.perf_counter()
    space_time = end_time - start_time
    return input_end - start_time, delta_end - input_end, end_time - delta_end, space_time


def run_gdal(r):
    # GDAL
    ########################################################################################################################
    start_time = t.perf_counter()

    # load gdal dataset
    clim_files = [] # list of datasets
    for file in future_files:
        clim_files.append(gdal.Open(file))

    clim_files.append(gdal.Open(past_files[0])) # past data as last file in list

    # rescale data
    scaled_ds = []
    for file in clim_files:
        scaled_ds.append(gdal.Warp('', file, targetAlignedPixels=True, format='VRT',
        dstSRS="EPSG:4326", xRes=resolution, yRes=resolution, dstNodata=noneVal,
        resampleAlg="near", outputBounds=crop_bounds))


    assert len(scaled_ds) == 13 and all(ds is not None for ds in scaled_ds)
    assert all(ds.RasterCount == 1 for ds in scaled_ds[:-1])
    assert scaled_ds[-1].RasterCount == 365
    assert all((ds.RasterYSize, ds.RasterXSize) == (72, 96) for ds in scaled_ds)
    assert all(np.allclose(ds.GetGeoTransform(), scaled_ds[0].GetGeoTransform(), rtol=0, atol=1e-8) for ds in scaled_ds)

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

    lat_p, lon_p = lat_lon_extract(data = scaled_ds[-1]) # PAST

    # get future data (time, lat, lon)
    future_dat = np.stack([file.ReadAsArray().astype(np.float32, copy=False) for file in scaled_ds[:-1]], axis=0)

    # get past data (read all 365 bands at once)
    past_dat = scaled_ds[-1].ReadAsArray().astype(np.float32, copy=False)

    # create time vector and get projection for final cube
    pastTime = pd.date_range("2019-01-01", periods=365, freq="D")
    projection = scaled_ds[0].GetProjection()

    input_end = t.perf_counter()

    # replace missing values before calculating means (propagate NaN)
    past_dat[past_dat == noneVal] = np.nan
    future_dat[future_dat == noneVal] = np.nan

    # setup to split array by month
    days_of_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    running_month = list(accumulate(days_of_month[:-1]))
    split_month = np.split(ary = past_dat, indices_or_sections = running_month, axis=0)

    # calculate monthly averages
    mon_mean = np.stack([mat.mean(axis=0) for mat in split_month], axis=0)

    # calculate delta
    delta = future_dat - mon_mean
    delta[(delta == noneVal) | ~np.isfinite(delta)] = np.nan

    delta_end = t.perf_counter()

    # future estimate (broadcast each monthly delta over its daily temperatures)
    future_est = np.empty_like(past_dat)
    start_day = 0
    for i, mat in enumerate(split_month):
        end_day = start_day + mat.shape[0]
        np.add(mat, delta[i], out=future_est[start_day:end_day])
        start_day = end_day
    future_est[~np.isfinite(future_est)] = noneVal

    # create nc4 file (final result only)
    write_cube(output_path(r, "gdal", "future_est"), future_est, lat_p, lon_p, pastTime, projection)

    # release the source and warped datasets before stopping the timer
    scaled_ds.clear()
    clim_files.clear()
    file = None

    end_time = t.perf_counter()
    gdal_time = end_time - start_time
    return input_end - start_time, delta_end - input_end, end_time - delta_end, gdal_time


def run_rasterio(r):
    # Rasterio
    ############################################################
    start_time = t.perf_counter()

    def align_and_crop(input_files):

        # Destination CRS is WGS84
        dst_crs = CRS.from_epsg(4326)

        # These coordinates are in degrees
        dst_bounds = crop_bounds

        # target resolution
        xres, yres = resolution, resolution

        # Output image transform
        left, bottom, right, top = dst_bounds
        dst_width = round((right - left) / xres)
        dst_height = round((top - bottom) / yres)

        dst_transform = affine.Affine(xres, 0.0, left,
                                  0.0, -yres, top)

        vrt_options = {
            'resampling': Resampling.nearest,
            'nodata': noneVal,
            'crs': dst_crs,
            'transform': dst_transform,
            'height': dst_height,
            'width': dst_width,
        }

        outList = []
        for path in input_files:
            with rio.open(path) as src:
                with WarpedVRT(src, **vrt_options) as vrt:

                    # Read all data into memory once.
                    data = vrt.read().astype(np.float32, copy=False)

            outList.append(data)

        return outList, dst_crs, dst_transform

    # run align and crop function
    future_data, future_crs, future_transform = align_and_crop(input_files = future_files)
    past_data, past_crs, past_transform = align_and_crop(input_files = past_files)

    # stack data
    assert all(data.shape == (1, 72, 96) for data in future_data)
    assert past_data[0].shape == (365, 72, 96)
    future_data = np.concatenate(future_data, axis=0)

    past_dat = past_data[0]
    future_dat = future_data

    # create time and coordinate vectors for final cube
    pastTime = pd.date_range("2019-01-01", periods=365, freq="D")
    lat_p = past_transform.f + np.arange(past_dat.shape[1]) * past_transform.e
    lon_p = past_transform.c + np.arange(past_dat.shape[2]) * past_transform.a
    projection = future_crs.to_wkt()

    input_end = t.perf_counter()

    # replace missing values before calculating means (propagate NaN)
    past_dat[past_dat == noneVal] = np.nan
    future_dat[future_dat == noneVal] = np.nan

    # setup to split array by month
    days_of_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    running_month = list(accumulate(days_of_month[:-1]))
    split_month = np.split(ary = past_dat, indices_or_sections = running_month, axis=0)

    # calculate monthly averages
    mon_mean = np.stack([mat.mean(axis=0) for mat in split_month], axis=0)

    # calculate delta
    delta = future_dat - mon_mean
    delta[(delta == noneVal) | ~np.isfinite(delta)] = np.nan

    delta_end = t.perf_counter()

    # future estimate (broadcast each monthly delta over its daily temperatures)
    future_est = np.empty_like(past_dat)
    start_day = 0
    for i, mat in enumerate(split_month):
        end_day = start_day + mat.shape[0]
        np.add(mat, delta[i], out=future_est[start_day:end_day])
        start_day = end_day
    future_est[~np.isfinite(future_est)] = noneVal

    # create nc4 file (final result only)
    write_cube(output_path(r, "rasterio", "future_est"), future_est, lat_p, lon_p, pastTime, projection)

    end_time = t.perf_counter()
    rasterio_time = end_time - start_time
    return input_end - start_time, delta_end - input_end, end_time - delta_end, rasterio_time


# compare saved cubes outside timed sections
########################################################################################################################
def read_cube(fileName):
    with nc.Dataset(fileName, 'r') as ds:
        data = np.ma.filled(ds.variables['value'][:], np.nan)
        data = np.where(data == noneVal, np.nan, data)
        lat = np.asarray(ds.variables['lat'][:])
        lon = np.asarray(ds.variables['lon'][:])
        time = ds.variables['time']
        dates = np.array([str(date) for date in nc.num2date(time[:], time.units)])
    return data, lat, lon, dates


def compare_cubes(r, library, name):
    expected, lat, lon, dates = read_cube(output_path(r, "spacetime", name))
    observed, lat2, lon2, dates2 = read_cube(output_path(r, library, name))
    assert expected.shape == observed.shape, (library, name, expected.shape, observed.shape)
    assert expected.shape == (365 if name in ("past", "future_est") else 12, 72, 96), expected.shape
    assert np.allclose(lat, lat2, rtol=0, atol=1e-5), (library, name, "latitude mismatch")
    assert np.allclose(lon, lon2, rtol=0, atol=1e-5), (library, name, "longitude mismatch")
    assert np.array_equal(dates, dates2), (library, name, "time mismatch")
    assert np.array_equal(np.isnan(expected), np.isnan(observed)), (library, name, "NoData mismatch")
    valid = np.isfinite(expected) & np.isfinite(observed)
    assert valid.any(), (library, name, "no valid cells")
    max_diff = np.max(np.abs(expected[valid] - observed[valid]))
    print(library, name, "maximum absolute difference:", max_diff)
    # Float32 reductions can differ slightly with array memory layout.
    assert np.allclose(expected, observed, rtol=1e-6, atol=0.0001, equal_nan=True), (library, name, max_diff)


# run benchmark
########################################################################################################################
libraries = [run_spacetime, run_gdal, run_rasterio]

# Randomize the six possible execution orders in blocks of six replicates.
rng = np.random.default_rng(42)
orders = list(permutations(range(3)))

for r in range(0, n_reps):

    print(r)

    if r % 6 == 0:
        order_indices = rng.permutation(6)

    order = orders[order_indices[r % 6]]
    for i in order:
        timings = libraries[i](r)
        stage_times = timings[:-1]
        total_time = sum(stage_times)
        for stage, elapsed in zip(stages, (*stage_times, total_time)):
            outTimes.append({"replicate": r, "library": names[i],
                             "stage": stage, "seconds": elapsed})
        print(names[i], total_time, "seconds")
        for stage, elapsed in zip(stages[:-1], stage_times):
            print("  ", stage, elapsed, "seconds")

    # validate the results before accepting the timings
    for library in ("gdal", "rasterio"):
        compare_cubes(r, library, "future_est")

    DF = pd.DataFrame(outTimes, columns=time_columns)
    DF.to_csv(os.path.join(output_dir, "decemberTest_streamlined_macbook.csv"), index=False)

print(DF)
summary = DF.groupby(["library", "stage"], sort=False)["seconds"].agg(["mean", "median", "std"]).reset_index()
print(summary)
