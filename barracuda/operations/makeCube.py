import numpy as np
import matplotlib.pyplot as plt
import netCDF4 as nc
from rasterAlign import *
from getCoords import *
from cuberator import *
from trimMultiBand import *


def cube_smasher(function = None, eq = None, fromFiles = False, **kwarg):

    # if files are true, then we put keys and values into lists
    # if they are .nc files in in order to process them (align etc.)
    if fromFiles == True:

        # initialize two lists that will hold keys and values for cubes
        cubeKeys = []
        cubeVal = []
        valueLenList = []

        # flag indexes that contain netcdf names and save
        for key, value in kwarg.items():

            # put keys and values into appropriate lists
            if ".tif" in str(value):
                # add to list if they are .nc objects (hang to keys as well)
                cubeKeys.append(key)
                cubeVal.append(value)

        # get lengths of values in key
        for i in range(len(cubeKeys)):

            if isinstance(cubeVal[i], list):
                valueLenList.append(len(cubeVal[i]))
            else:
                valueLenList.append(1)

        # flatten to ensure is an array
        cubeVal = np.array(cubeVal).flatten()



        # call the raster align function 4326 vs 3857 nonVal SRS resolution
        alignedRasters = raster_align(rastNames=cubeVal, noneVal=-9999, resolution=None, SRS=4326)

        # call the raster trim function which trims all data sets and creates list of matrices
        # including the common dimensions list and the geotransform vector
        trimmedRasters = raster_trim_multi(alignedRasters)

        # remove no data values
        for i in range(len(trimmedRasters)-2):
            trimmedRasters[i][trimmedRasters[i] == -9999] = np.nan

        # get coordinates
        rasterCoords = get_coords(trimmedRasters)

        # put the trimmed arrays into the corresponding keys

        # first we need to break list of aligned rasters into smaller lists for each key
        it = iter(trimmedRasters)
        RastsLists = [[next(it) for _ in range(size)] for size in valueLenList]

        for i in range(len(RastsLists)):
            if len(RastsLists[i]) == 1:
                RastsLists[i] = np.array(RastsLists[i])


        # make a new dictionary
        tempDict = dict(zip(cubeKeys, RastsLists))

        # replace old values with those from the new dictionary
        outDict = {key: tempDict.get(key, kwarg[key]) for key in kwarg}

        # do operations as below
        if function == None:

            y = eval(eq, outDict)

        if eq == None:

            y = function(**outDict)


    if fromFiles == False:

        rasterCoords = None

        if function == None:

            y = eval(eq, kwarg)

        if eq == None:

            y = function(**kwarg)

    return [y, rasterCoords]







