import numpy as np
from osgeo import gdal
from barracuda.objects.cubeObject import cube

def make_cube(data = None, variables = None, cubePerVar=False, writeCube=False):
    if variables == None or len(variables) <= 1 and cubePerVar == False:

        dataList = []

        for i in range(len(data.extract_original_data())):
            for j in range(data.number_of_bands()[i]):

                dataList.append(gdal.BuildVRT("", data.extract_original_data()[i], bandList = [j+1]))

        fullCube = gdal.BuildVRT("", dataList, separate=True)

        cubeObj = cube(fullCube)

    return cubeObj








