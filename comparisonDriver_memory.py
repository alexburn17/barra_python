from __future__ import division

########################################################################################################################
# Spacetime computational benchmark: climate delta-method case study
# Based on comparisonDriver_streamlined_stages_long.py.
# Each library/replicate runs in a fresh Python subprocess. Only the libraries
# required by that workflow are imported in its worker. Import/startup time and
# final numerical validation are excluded from measured workflow times.
# Memory = OS-reported process peak resident set size (RSS), not total system RAM.
# Stage peaks are cumulative high-water marks; total peak is NOT their sum.
# GDAL and Rasterio write only the final cube. Spacetime writes its usual four cubes.
# Final saved cubes are compared against GDAL; agreement is not independent
# validation of the climate projections against observations.
# Python 3.9+, macOS/Linux. Edit settings and run normally in PyCharm.
########################################################################################################################

import glob
from itertools import accumulate, permutations
import json
import math
import os
from pathlib import Path
import random
import resource
import subprocess
import sys
import tempfile
import time as t
import warnings

# read in data set / benchmark settings (edit these)
########################################################################################################################
future_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/"
past_path = "/Users/pburnham/Documents/geospatialData/chelsa_data/tmax_day_2019/"

# Files must be ordered January to December; historical file must contain 365 bands.
future_files = sorted(glob.glob(os.path.join(future_path, "*.tif")))
past_files = sorted(glob.glob(os.path.join(past_path, "*.nc")))

resolution = 1/12
noneVal = -9999
crop_bounds = [-74, 42, -66, 48]

n_reps = 20  # use 1 for a pilot; increase to the final replication count
machine = "mac_studio"  # change to macbook_pro on the other machine
seed = 42
cache_mib = None  # None preserves previous driver defaults; set 256 to match sweep cache
worker_timeout = 3600  # maximum seconds per worker
atol = 0.0001  # absolute comparison tolerance in the stored temperature units
rtol = 1e-6
stop_on_mismatch = False  # still save metrics and mark mismatches in all CSVs
keep_cubes = True  # False removes temporary cubes after each replicate is validated
output_parent = Path(__file__).resolve().parent

########################################################################################################################
# Implementation (no edits normally needed below this line)
########################################################################################################################
stages = ["input_prep", "monthly_delta", "final_estimate_write", "total"]
names = ["Spacetime", "GDAL", "Rasterio"]
GIB = 1024 ** 3


def peak_rss_bytes():
    # macOS reports bytes; Linux reports KiB.
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        return int(value)
    if sys.platform.startswith("linux"):
        return int(value * 1024)
    raise RuntimeError("Peak RSS units not established for this operating system")


class Profiler:
    def __init__(self):
        import psutil
        self.process = psutil.Process()
        self.rows = []

    def start(self):
        self.baseline = self.process.memory_info().rss
        self.pre_peak = peak_rss_bytes()
        self.last = t.perf_counter()

    def checkpoint(self, stage):
        elapsed = t.perf_counter() - self.last
        peak = peak_rss_bytes()
        rss = self.process.memory_info().rss
        self.rows.append(dict(stage=stage, seconds=elapsed,
                              baseline_rss_gib=self.baseline/GIB,
                              pre_run_peak_rss_gib=self.pre_peak/GIB,
                              end_rss_gib=rss/GIB,
                              peak_rss_gib=peak/GIB,
                              peak_minus_baseline_gib=max(0, peak-self.baseline)/GIB,
                              peak_increase_since_start_gib=max(0, peak-self.pre_peak)/GIB))
        # Exclude checkpoint overhead from the next timing interval.
        self.last = t.perf_counter()

    def results(self):
        total = dict(self.rows[-1])
        total.update(stage="total", seconds=sum(row["seconds"] for row in self.rows))
        return self.rows + [total]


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


def run_spacetime(r, profiler):
    # spacetime python
    ########################################################################################################################


    profiler.start()

    # load data
    ds_future = st.read_data(future_files) # read data
    ds_past = st.read_data(past_files) # read data

    # align files
    future = st.raster_align(data = ds_future, SRS = 4326, resolution = resolution, noneVal = noneVal, algorithm = "near", method = "corners", ul = [crop_bounds[0], crop_bounds[3]], lr = [crop_bounds[2], crop_bounds[1]])
    past = st.raster_align(data = ds_past, SRS = 4326, resolution = resolution, noneVal = noneVal, algorithm = "near", method = "corners", ul = [crop_bounds[0], crop_bounds[3]], lr = [crop_bounds[2], crop_bounds[1]])

    # make time vecs
    futureTime = st.cube_time(start="2040-1-1", length=12, scale = "month") # create spacetime time object
    pastTime = st.cube_time(start="2019-1-1", length=365, scale = "day") # create spacetime time object

    # make cubes
    future = st.make_cube(data = future, fileName = output_path(r, "spacetime", "future"), organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = futureTime)
    past = st.make_cube(data = past, fileName = output_path(r, "spacetime", "past"), organizeFiles = "filestotime", organizeBands = "bandstotime", timeObj = pastTime)

    profiler.checkpoint("input_prep")

    # make future delta estimates
    monthly_past = st.scale_time(cube = past, scale = "month", method = "mean") # calculate monthly temp
    delta = st.cube_smasher(eq = "np.where((ft == nd) | ~np.isfinite(ft) | (ps == nd) | ~np.isfinite(ps), nd, ft - ps)", parentCube = future, ft = future, ps = monthly_past, np = np, nd = noneVal, fileName = output_path(r, "spacetime", "delta")) # create deltas
    delta_expand = st.expand_time(cube = delta, target_time = past.get_time(), starting_scale = "month", target_scale = "day") # expand time to day level
    profiler.checkpoint("monthly_delta")

    future_est = st.cube_smasher(eq = "np.where((d == nd) | ~np.isfinite(d) | (ps == nd) | ~np.isfinite(ps), nd, d + ps)", parentCube = past, d = delta_expand, ps = past, np = np, nd = noneVal, fileName = output_path(r, "spacetime", "future_est")) # create deltas



    # close all NetCDF files before stopping the timer
    for cube in (future, past, delta, future_est):
        cube.get_GDAL_data().close()
    ds_future = ds_past = None

    profiler.checkpoint("final_estimate_write")
    return profiler.results()


def run_gdal(r, profiler):
    # GDAL
    ########################################################################################################################
    profiler.start()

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
    assert all((ds.RasterYSize, ds.RasterXSize) == (grid_height, grid_width) for ds in scaled_ds)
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

    profiler.checkpoint("input_prep")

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

    profiler.checkpoint("monthly_delta")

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

    profiler.checkpoint("final_estimate_write")
    return profiler.results()


def run_rasterio(r, profiler):
    # Rasterio
    ############################################################
    profiler.start()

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
    assert all(data.shape == (1, grid_height, grid_width) for data in future_data)
    assert past_data[0].shape == (365, grid_height, grid_width)
    future_data = np.concatenate(future_data, axis=0)

    past_dat = past_data[0]
    future_dat = future_data

    # create time and coordinate vectors for final cube
    pastTime = pd.date_range("2019-01-01", periods=365, freq="D")
    lat_p = past_transform.f + np.arange(past_dat.shape[1]) * past_transform.e
    lon_p = past_transform.c + np.arange(past_dat.shape[2]) * past_transform.a
    projection = future_crs.to_wkt()

    profiler.checkpoint("input_prep")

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

    profiler.checkpoint("monthly_delta")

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

    profiler.checkpoint("final_estimate_write")
    return profiler.results()


# compare saved cubes outside timed and memory-profiled worker processes
########################################################################################################################
def read_cube(fileName):
    with nc.Dataset(fileName, 'r') as ds:
        var = ds.variables['value']
        data = np.ma.asarray(var[:], dtype=np.float64).filled(np.nan)
        data[data == noneVal] = np.nan
        lat = np.asarray(ds.variables['lat'][:])
        lon = np.asarray(ds.variables['lon'][:])
        time = ds.variables['time']
        dates = np.array([str(date) for date in nc.num2date(
            time[:], time.units, calendar=getattr(time, 'calendar', 'standard'))])
        # Prefer the stored projection, with the cube's CRS code as a fallback.
        crs = ""
        if 'spatial_ref' in ds.variables:
            crs = getattr(ds.variables['spatial_ref'], 'spatial_ref', '')
        if not crs:
            crs = getattr(var, 'code', '')
        return data, lat, lon, dates, str(crs)


def is_wgs84(crs):
    from osgeo import osr
    if not crs:
        return False
    actual = osr.SpatialReference()
    target = osr.SpatialReference()
    target.ImportFromEPSG(4326)
    # Spacetime versions may store the EPSG code instead of WKT.
    text = 'EPSG:' + crs if crs.isdigit() else crs
    try:
        if actual.SetFromUserInput(text) != 0:
            return False
        actual.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        target.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        return bool(actual.IsSame(target))
    except Exception:
        return False


def coords_match(a, b):
    return bool(a.shape == b.shape and np.allclose(a, b, rtol=0, atol=1e-5))


def compare_arrays(expected, observed, absolute_tol, relative_tol):
    # Use float64 for errors to avoid Float32 rounding in the validation itself.
    # Percentages are calculated only for cells valid in both cubes.
    result = dict(n_cells=int(expected.size), n_valid=0, n_both_missing=0,
                  n_missing_mismatch=None, n_infinite=None, n_exact=None,
                  n_within_tolerance=None, pct_exact=None, pct_within_tolerance=None,
                  mae=None, rmse=None, max_abs_error=None, mean_signed_error=None,
                  values_match=False)
    if expected.shape != observed.shape:
        return result
    missing_ref = np.isnan(expected)
    missing_obs = np.isnan(observed)
    valid = np.isfinite(expected) & np.isfinite(observed)
    result.update(n_valid=int(valid.sum()), n_both_missing=int((missing_ref & missing_obs).sum()),
                  n_missing_mismatch=int((missing_ref != missing_obs).sum()),
                  n_infinite=int((np.isinf(expected) | np.isinf(observed)).sum()))
    if not valid.any():
        return result
    ref = expected[valid].astype(np.float64, copy=False)
    obs = observed[valid].astype(np.float64, copy=False)
    diff = obs - ref
    exact = int(np.count_nonzero(diff == 0))
    within = int(np.count_nonzero(np.isclose(obs, ref, atol=absolute_tol, rtol=relative_tol)))
    result.update(n_exact=exact, n_within_tolerance=within,
                  pct_exact=100*exact/len(diff), pct_within_tolerance=100*within/len(diff),
                  mae=float(np.mean(np.abs(diff))), rmse=float(np.sqrt(np.mean(diff**2))),
                  max_abs_error=float(np.max(np.abs(diff))), mean_signed_error=float(np.mean(diff)),
                  values_match=bool(within == len(diff) and result['n_missing_mismatch'] == 0
                                    and result['n_infinite'] == 0))
    return result


def compare_cubes(r, library):
    expected, lat, lon, dates, ref_crs = read_cube(output_path(r, 'gdal', 'future_est'))
    observed, lat2, lon2, dates2, obs_crs = read_cube(output_path(r, library.lower(), 'future_est'))
    shape_match = expected.shape == observed.shape == (365, grid_height, grid_width)
    latitude_match = coords_match(lat, lat2)
    longitude_match = coords_match(lon, lon2)
    # Check both time axes against the intended historical daily calendar.
    wanted = np.array([str(date) for date in pd.date_range('2019-01-01', periods=365, freq='D')])
    time_match = bool(np.array_equal(dates, dates2) and np.array_equal(dates, wanted))
    crs_match = is_wgs84(ref_crs) and is_wgs84(obs_crs)
    metrics = compare_arrays(expected, observed, atol, rtol)
    passed = bool(shape_match and latitude_match and longitude_match and time_match
                  and crs_match and metrics['values_match'])
    return dict(machine=machine, replicate=r, library=library, reference='GDAL',
                shape_match=shape_match, latitude_match=latitude_match,
                longitude_match=longitude_match, time_match=time_match, crs_match=crs_match,
                reference_crs=ref_crs, output_crs=obs_crs,
                atol=atol, rtol=rtol, validation='match' if passed else 'mismatch', **metrics)


# independent worker: import only dependencies required by the selected workflow
########################################################################################################################
def configure(config):
    global future_files, past_files, resolution, crop_bounds, noneVal, output_dir
    global grid_height, grid_width, cache_mib
    future_files = config['future_files']
    past_files = config['past_files']
    resolution = config['resolution']
    crop_bounds = config['crop_bounds']
    noneVal = config['noneVal']
    output_dir = config['output_dir']
    grid_height = config['grid_height']
    grid_width = config['grid_width']
    cache_mib = config['cache_mib']


def worker(config):
    global np, pd, nc, st, gdal, rio, CRS, affine, Resampling, WarpedVRT
    configure(config)
    import numpy as np
    from importlib.metadata import version
    warnings.simplefilter(action='ignore', category=FutureWarning)
    library = config['library']
    # Avoid importing the other competing interfaces in each process.
    if library == 'Spacetime':
        import spacetimepy as st
        from osgeo import gdal
        if cache_mib is not None:
            gdal.SetCacheMax(cache_mib * 1024 ** 2)
        info = dict(package_version=version('spacetimepy'),
                    gdal_runtime=gdal.VersionInfo('RELEASE_NAME'),
                    cache_bytes=gdal.GetCacheMax())
        rows = run_spacetime(config['replicate'], Profiler())
    elif library == 'GDAL':
        from osgeo import gdal
        import pandas as pd
        import netCDF4 as nc
        if cache_mib is not None:
            gdal.SetCacheMax(cache_mib * 1024 ** 2)
        info = dict(package_version=gdal.__version__,
                    gdal_runtime=gdal.VersionInfo('RELEASE_NAME'),
                    cache_bytes=gdal.GetCacheMax())
        rows = run_gdal(config['replicate'], Profiler())
    elif library == 'Rasterio':
        import rasterio as rio
        from rasterio.crs import CRS
        import affine
        from rasterio.enums import Resampling
        from rasterio.vrt import WarpedVRT
        from rasterio.env import get_gdal_config
        import pandas as pd
        import netCDF4 as nc
        opts = {} if cache_mib is None else {'GDAL_CACHEMAX': cache_mib * 1024 ** 2}
        with rio.Env(**opts):
            info = dict(package_version=rio.__version__, gdal_runtime=rio.__gdal_version__,
                        cache_bytes=get_gdal_config('GDAL_CACHEMAX'))
            rows = run_rasterio(config['replicate'], Profiler())
    else:
        raise ValueError(library)
    for row in rows:
        row.update(machine=config['machine'], replicate=config['replicate'], library=library,
                   order_position=config['order_position'], **info)
    return rows


def launch_worker(config):
    # A fresh interpreter is used even when PyCharm launches the main driver.
    worker_dir = Path(output_dir) / 'worker_logs'
    worker_dir.mkdir(exist_ok=True)
    prefix = worker_dir / f"{config['replicate']}_{config['library'].lower()}"
    config_path = prefix.with_suffix('.json')
    result_path = prefix.with_suffix('.result.json')
    log_path = prefix.with_suffix('.log')
    config_path.write_text(json.dumps(config, indent=2))
    command = [sys.executable, str(Path(__file__).resolve()), '--worker',
               str(config_path), str(result_path)]
    with log_path.open('w') as log:
        completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT,
                                   timeout=worker_timeout)
    if completed.returncode != 0 or not result_path.exists():
        raise RuntimeError(f"{config['library']} worker failed; inspect {log_path}")
    return json.loads(result_path.read_text())


# run benchmark (parent process; all numerical comparisons occur here)
########################################################################################################################
def main():
    global np, pd, nc, output_dir, grid_height, grid_width, future_files, past_files
    import numpy as np
    import pandas as pd
    import netCDF4 as nc
    import platform
    from osgeo import gdal

    if len(future_files) != 12 or len(past_files) != 1:
        raise ValueError(f'Expected 12 future TIFFs and one historical NetCDF; found {len(future_files)} and {len(past_files)}')
    if n_reps < 1 or resolution <= 0:
        raise ValueError('n_reps and resolution must be positive')
    future_files = [str(Path(p).resolve()) for p in future_files]
    past_files = [str(Path(p).resolve()) for p in past_files]
    # All bounds must already lie on the target grid so GDAL target-aligned
    # pixels and the explicit Rasterio transform produce the same dimensions.
    xmin, ymin, xmax, ymax = crop_bounds
    if xmax <= xmin or ymax <= ymin or not all(math.isclose(v/resolution, round(v/resolution), abs_tol=1e-8, rel_tol=0) for v in crop_bounds):
        raise ValueError('Bounds must be increasing and lie on integer multiples of the resolution')
    grid_height = round((ymax-ymin)/resolution)
    grid_width = round((xmax-xmin)/resolution)
    output_dir = tempfile.mkdtemp(prefix=f'delta_benchmark_memory_{machine}_', dir=str(output_parent))
    print('Output directory:', output_dir, flush=True)
    print('Future files (assumed January to December):', [Path(p).name for p in future_files], flush=True)
    # Preserve the prior workflow's raw-value convention; report input encoding.
    encoding = []
    for path in past_files + future_files:
        source = gdal.Open(path)
        if source is None:
            raise RuntimeError('Cannot open ' + path)
        band = source.GetRasterBand(1)
        encoding.append(dict(path=path, bands=source.RasterCount, units=band.GetUnitType(),
                             scale=band.GetScale(), offset=band.GetOffset(), nodata=band.GetNoDataValue()))
        band = source = None
    settings = dict(machine=machine, n_reps=n_reps, seed=seed, cache_mib=cache_mib,
                    future_files=future_files, past_files=past_files, resolution=resolution,
                    crop_bounds=crop_bounds, noneVal=noneVal, grid_height=grid_height,
                    grid_width=grid_width, output_dir=output_dir, atol=atol, rtol=rtol,
                    python=platform.python_version(), system=platform.platform(),
                    architecture=platform.machine(), source_encoding=encoding,
                    keep_cubes=keep_cubes)
    Path(output_dir, 'settings.json').write_text(json.dumps(settings, indent=2))
    print(f'{n_reps} replicates; {3*n_reps} individual workers', flush=True)
    outTimes, accuracy = [], []
    orders = list(permutations(names))
    rng = random.Random(seed)
    for r in range(n_reps):
        if r % len(orders) == 0:
            rng.shuffle(orders)
        order = orders[r % len(orders)]
        trial_rows = []
        for position, library in enumerate(order, 1):
            print(f'Replicate {r+1}/{n_reps}: {library}', flush=True)
            config = dict(settings, library=library, replicate=r, order_position=position)
            rows = launch_worker(config)
            trial_rows.extend(rows)
            total = rows[-1]
            print(f"  {total['seconds']:.3f} s; peak RSS {total['peak_rss_gib']*1024:.1f} MiB", flush=True)
        # GDAL is the common reference. Keep quantitative results even on mismatch.
        matches = {'GDAL': 'reference'}
        for library in ('Spacetime', 'Rasterio'):
            metrics = compare_cubes(r, library)
            accuracy.append(metrics)
            matches[library] = metrics['validation']
            print(library, metrics['validation'], 'MAE:', metrics['mae'],
                  'RMSE:', metrics['rmse'], 'max abs error:', metrics['max_abs_error'], flush=True)
        for row in trial_rows:
            row['validation'] = matches[row['library']]
            row['replicate_validation'] = 'match' if all(matches[n] == 'match' for n in ('Spacetime', 'Rasterio')) else 'mismatch'
        outTimes.extend(trial_rows)
        DF = pd.DataFrame(outTimes)
        DF = DF[['machine', 'replicate', 'library', 'stage', 'seconds', 'baseline_rss_gib',
                 'pre_run_peak_rss_gib', 'end_rss_gib', 'peak_rss_gib', 'peak_minus_baseline_gib',
                 'peak_increase_since_start_gib', 'validation', 'replicate_validation',
                 'order_position', 'package_version', 'gdal_runtime', 'cache_bytes']]
        DF.to_csv(Path(output_dir, 'case_study_time_memory.csv'), index=False)
        pd.DataFrame(accuracy).to_csv(Path(output_dir, 'case_study_accuracy.csv'), index=False)
        if stop_on_mismatch and 'mismatch' in matches.values():
            raise RuntimeError('Output mismatch. See case_study_accuracy.csv; cubes retained.')
        if not keep_cubes and 'mismatch' not in matches.values():
            for path in Path(output_dir).glob(f'{r}_*.nc4'):
                path.unlink()
    # Only summarize replicates where both competitors passed validation.
    passed = DF[DF['replicate_validation'] == 'match']
    summary = passed.groupby(['library', 'stage'], sort=False)[['seconds', 'peak_rss_gib', 'peak_minus_baseline_gib']].agg(['mean', 'median', 'std'])
    print(summary.to_string())
    print('Results:', output_dir)


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--worker':
        configuration = json.loads(Path(sys.argv[2]).read_text())
        result = worker(configuration)
        Path(sys.argv[3]).write_text(json.dumps(result, allow_nan=False))
    else:
        main()
