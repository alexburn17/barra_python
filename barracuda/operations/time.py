import pandas as pd
import netCDF4 as nc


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
