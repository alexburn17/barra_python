from osgeo import gdal
from osgeo import osr
import numpy as np
import netCDF4 as nc
import re


class cube(object):

    def __init__(self, inputCube):

        # save as barracuda object
        self.cubeObj = inputCube


    # returns a netcdf4 object
    def extract_original_data(self):

        return self.cubeObj


    def extract_units(self):

        out = self.cubeObj.variables['lon'].units

        return out


    def number_of_bands(self):

        out = self.cubeObj.variables["time"].shape[0]

        return out

    def extract_time(self):

        out = self.cubeObj.variables["time"][:]

        return out

    def get_raster_dimensions(self):

        y = len(self.cubeObj.variables["lat"][:])
        x = len(self.cubeObj.variables["lon"][:])

        out = [x, y]
        return out

    def get_latitude(self):

        out = self.cubeObj.variables["lat"][:]

        return out

    def get_longitude(self):

        out = self.cubeObj.variables["lon"][:]

        return out

    def get_raster_data(self):

        out = self.cubeObj.variables["value"][:]

        return out

    def upper_left_corner(self):

        y = self.get_longitude()[0]
        x = self.get_latitude()[0]

        out = [x,y]

        return out


    def pixel_size(self):

        long = self.get_longitude()

        pixel_size = abs(long[0]-long[1])

        return pixel_size

    def get_nodata_value(self):

        out = self.cubeObj.variables["value"].missing

        return out

    def extract_epsg_code(self):

        out = self.cubeObj.variables["value"].code

        return out