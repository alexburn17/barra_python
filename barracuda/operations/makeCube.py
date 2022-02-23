import numpy as np
import netCDF4 as nc
from osgeo import gdal
from barracuda.objects.cubeMeta import cube_meta
from barracuda.objects.writeNETCDF import write_netcdf
from barracuda.objects.cubeObject import cube


def make_cube(data = None, variables = None, cubePerVar=False, writeCube=False, fileName = None):
    if variables == None or len(variables) <= 1 and cubePerVar == False:

        # merge gdal datasets to one interum gdal cube
        dataList = []
        tempMat = []

        for i in range(len(data.extract_original_data())):

            tempArray = data.get_raster_data()[i]
            obj = data.extract_original_data()[i]
            tempMat.append(tempArray)

            for j in range(data.number_of_bands()[i]):
                # build vrt object
                dataList.append(gdal.BuildVRT("", obj, bandList = [j+1]))


        outMat = np.dstack(tempMat)

        fullCube = gdal.BuildVRT("", dataList, separate=True)

        # make gdal cube to query data and metadata
        gdalCube = cube_meta(fullCube)

        # make netcdf4 cube
        preCube = write_netcdf(cube=gdalCube, dataset=outMat, fileName=fileName)

        cubeObj = cube(preCube)

        return cubeObj
