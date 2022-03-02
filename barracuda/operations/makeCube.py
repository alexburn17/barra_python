import numpy as np
import netCDF4 as nc
from osgeo import gdal
from barracuda.objects.cubeMeta import cube_meta
from barracuda.objects.writeNETCDF import write_netcdf
from barracuda.objects.cubeObject import cube
from itertools import accumulate

def make_cube(data = None, fileName = None, organizeFiles = "stack"):

    # merge gdal datasets to one interum gdal cube
    dataList = []
    tempMat = []
    numBands = []

    for i in range(len(data.extract_original_data())):

        tempArray = data.get_raster_data()[i]
        obj = data.extract_original_data()[i]
        bandNum = data.number_of_bands()[i]

        tempMat.append(tempArray)
        numBands.append(bandNum)

        for j in range(bandNum):
            # build vrt object
            dataList.append(gdal.BuildVRT("", obj, bandList = [j+1]))

    # split meta data cube by number of bands
    metaDataSplit = split_list(input = dataList, index = numBands)

    # split data cube by number of bands
    dataSplit = split_list(input = tempMat, index = numBands)


    if organizeFiles == "stack":

        # stack data arrays
        outMat = np.dstack(tempMat)

        # make a virtual cube for vrt layers
        fullCube = gdal.BuildVRT("", dataList, separate=True)

        # make gdal cube to query data and metadata
        gdalCube = cube_meta(fullCube)

        # make netcdf4 cube
        preCube = write_netcdf(cube=gdalCube, dataset=outMat, fileName=fileName)

        # make a cube object
        cubeObj = cube(preCube)

    return cubeObj



# helper function to split list by band numbers
def split_list(input, index):

    # split lists
    out = [input[x - y: x] for x, y in zip(
        accumulate(index), index)]

    return out




