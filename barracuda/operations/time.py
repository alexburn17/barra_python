import pandas as pd
import netCDF4 as nc
import numpy as np


########################################################################################################################
def cube_time(start=None, length=None, scale=None):

    if scale == "year":

        dates = pd.date_range(start, periods=length, freq="Y").tolist() #.astype(str)
        #dates = nc.chartostring(dates)

    if scale == "month":

        dates = pd.date_range(start, periods=length, freq="M").tolist()

    if scale == "day":

        dates = pd.date_range(start, periods=length, freq="D").tolist()

    return dates
########################################################################################################################



########################################################################################################################
def return_time(timeObject, resolution):

    if resolution == "year":

        timeList = nc.num2date(timeObject, timeObject.units)
        yearList = [x.year for x in timeList]

        newList = yearList

    if resolution == "day" or resolution == 'month':

        timeList = nc.num2date(timeObject, timeObject.units)

        yearList = [x.year for x in timeList]
        monthList = [x.month for x in timeList]
        dayList = [x.day for x in timeList]

        df = pd.DataFrame({'yy': yearList, 'mm': monthList,'dd': dayList})

        df2 = df[["yy", "mm", "dd"]].copy()
        df2.columns = ["year", "month", "day"]

        newList = pd.to_datetime(df2)

    return newList


########################################################################################################################





########################################################################################################################
def scale_time(cube, scale, method):

    format = cube.extract_time()

    if "pandas.core.series" in str(type(format)):

        dictArray = cube.get_raster_data()
        ds = dictArray["SpA"]
        ds = ds.where(ds != cube.get_nodata_value())

        if scale == "month" and method == "mean":
            x = ds.resample(time="1M").mean(skipna=False)
        if scale == "year" and method == "mean":
            x = ds.resample(time="1Y").mean(skipna=False)
        if scale == "month" and method == "max":
            x = ds.resample(time="1M").max(skipna=False)
        if scale == "year" and method == "max":
            x = ds.resample(time="1Y").max(skipna=False)

    else:
         print("Error! Time vector is not a date object. Add a date object to your cube and try again.")
         quit() # exit program and display message when no file names provided
    return x

########################################################################################################################
