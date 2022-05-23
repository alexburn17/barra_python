import pandas as pd
import netCDF4 as nc
import numpy as np
from barracuda.objects.interumCube import interum_cube


########################################################################################################################
def cube_time(start=None, length=None, scale=None):

    if scale == "year":

        dates = pd.date_range(start, periods=length, freq="Y").tolist()

    if scale == "month":

        dates = pd.date_range(start, periods=length, freq="M").tolist()

    if scale == "day":

        dates = pd.date_range(start, periods=length, freq="D").tolist()

    out = pd.to_datetime(dates)


    return out
########################################################################################################################



########################################################################################################################
def return_time(timeObject):

    timeList = nc.num2date(timeObject, timeObject.units)
    a = [np.datetime64(x) for x in timeList]
    np64 = pd.to_datetime(a)

    return np64

########################################################################################################################





########################################################################################################################
def select_time(cube, range="entire", scale = None, element=None):

    ds  = cube.get_raster_data()

    if range == "entire":

        # select the element
        if scale == "day":
            x = ds.where(ds['time.day'] == element, drop=True)
        if scale == "month":
            x = ds.where(ds['time.month'] == element, drop=True)
        if scale == "year":
            x = ds.where(ds['time.year'] == element, drop=True)

        out = x

    else:

        x=ds.sel(time=slice(range[0], range[1]))

        if element != None:
            # select the element
            if scale == "day":
                x = x.where(x['time.day'] == element, drop=True)
            if scale == "month":
                x = x.where(x['time.month'] == element, drop=True)
            if scale == "year":
                x = x.where(x['time.year'] == element, drop=True)

        if len(ds.shape) >= 4:
            filestovar = True
        else:
            filestovar = False

        ret = interum_cube(cube = cube, array = x, structure = filestovar)

    return ret



########################################################################################################################





########################################################################################################################
def scale_time(cube, scale, method):

    format = cube.extract_time()

    if "DatetimeIndex" in str(type(format)):

        dictArray = cube.get_raster_data()
        ds = dictArray.where(dictArray != cube.get_nodata_value())

        if scale == "month" and method == "mean":
            x = ds.resample(time="1M").mean(skipna=False)
        if scale == "year" and method == "mean":
            x = ds.resample(time="1Y").mean(skipna=False)
        if scale == "day" and method == "mean":
            x = ds.resample(time="1D").mean(skipna=False)
        if scale == "month" and method == "max":
            x = ds.resample(time="1M").max(skipna=False)
        if scale == "year" and method == "max":
            x = ds.resample(time="1Y").max(skipna=False)
        if scale == "day" and method == "max":
            x = ds.resample(time="1D").max(skipna=False)

        if len(ds.shape) >= 4:
            filestovar = True
        else:
            filestovar = False

        ret = interum_cube(cube = cube, array = x, structure = filestovar)

    else:
         print("Error! Time vector is not a date object. Add a date object to your cube and try again.")
         quit() # exit program and display message when no file names provided
    return ret

########################################################################################################################
