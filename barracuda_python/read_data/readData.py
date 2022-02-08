from osgeo import gdal
from osgeo import osr
import numpy as np
import netCDF4 as nc
import imageio as im
import time







class read_data(object):

    def __init__(self, dataList):

        # Initialize an emty storage matrix
        objMat = [[0] * len(dataList) for i in range( 5 )]

        # create a list of rasters
        for i in range(len(dataList)):
            if ".nc" in dataList[i]:
                objMat[0][i] = nc.Dataset(dataList[i], "w", format="NETCDF4")
            else:

                # main data set opened in gdal
                objMat[0][i] = gdal.Open(dataList[i])

                # get projection data
                objMat[1][i] = osr.SpatialReference(wkt=objMat[0][i].GetProjection())

                # extract geo transform from gdal object
                objMat[2][i]=objMat[0][i].GetGeoTransform()

                # set time vector
                max = objMat[0][i].RasterCount
                min = 0

                objMat[3][i] = np.arange(min, max, 1)

                objMat[4][i] = dataList[i]

        # save as barracuda object
        self.barracudaObject = objMat


    # returns a list of gdal or netcdf4 objects
    def extract_original_data(self):

        return self.barracudaObject[0]


    # returns a list of SRS codes for each raster
    def extract_epsg_code(self):

        epsgList = []
        for i in range(len(self.barracudaObject[0])):

            code = self.barracudaObject[1][i].GetAttrValue('AUTHORITY',1)
            epsgList.append("EPSG:" + str(code))

        return epsgList



    def extract_units(self):

        unitList = []
        for i in range(len(self.barracudaObject[0])):
            unit = self.barracudaObject[1][i].GetAttrValue('UNIT',0)

            unitList.append(unit)

        return unitList



    def upper_left_corner(self):

        cornerList = []
        for i in range(len(self.barracudaObject[0])):

            v = self.barracudaObject[2][i]
            corner = [v[i] for i in [3,0]]

            cornerList.append(corner)

        return cornerList




    def pixel_size(self):

        sizeList = []
        for i in range(len(self.barracudaObject[0])):

            v = self.barracudaObject[2][i]
            size = v[1]

            sizeList.append(size)

        return sizeList


    def number_of_bands(self):

        bandList = []
        for i in range(len(self.barracudaObject[0])):

            bands = self.barracudaObject[0][i].RasterCount

            bandList.append(bands)

        return bandList


    def extract_time(self):

        return self.barracudaObject[3]

    def get_raster_dimensions(self):

        dimList = []
        for i in range(len(self.barracudaObject[0])):

            xDim = self.barracudaObject[0][i].RasterXSize
            yDim = self.barracudaObject[0][i].RasterYSize

            tempTup = tuple([xDim, yDim])
            dimList.append(tempTup)

        return dimList


    def get_data_range(self):

        rangeList = []
        for i in range(len(self.barracudaObject[0])):

            band = (self.barracudaObject[0][i].GetRasterBand(1))
            max = band.GetMaximum()
            min = band.GetMinimum()

            tempTup = tuple([min, max])
            rangeList.append(tempTup)

        return rangeList

    def get_nodata_value(self):

        nodatList = []

        for i in range(len(self.barracudaObject[0])):

            band = (self.barracudaObject[0][i].GetRasterBand(1))
            nodat = band.GetNoDataValue()

            nodatList.append(nodat)

        return nodatList



    def get_bands(self, min=1, max=2, rasters=None):

        outList = []

        if rasters==None:
            rasters = [0]

        for i in range(len(rasters)):
            tempMat = []
            obj = self.barracudaObject[0][rasters[i]]

            for j in range(max-min+1):

                band = obj.GetRasterBand(j+1).ReadAsArray()
                tempMat.append(band)
                #print(j)

            outMat = np.stack(tempMat, axis=2)
            outList.append(outMat)

        return outList


    def get_latitude(self):

        outList = []

        for i in range(len(self.barracudaObject[0])):

            # pixel size
            ysize = -self.pixel_size()[i]

            # dimensions
            height = self.get_raster_dimensions()[i][1]

            # upper left corner
            y = self.upper_left_corner()[i][0]

            # dimensions from 0 to max dims of dataset
            my=np.arange(start=0, stop=height)

            # get lats
            latVec = np.multiply(my, ysize) + y # latitude vector

            outList.append(latVec)

        return outList


    def get_longitude(self):

        outList = []

        for i in range(len(self.barracudaObject[0])):

            # pixel size
            xsize = self.pixel_size()[i]

            # dimensions
            width = self.get_raster_dimensions()[i][0]

            # upper left corner
            x = self.upper_left_corner()[i][1]

            # dimensions from 0 to max dims of dataset
            mx=np.arange(start=0, stop=width)

            # get lats
            longVec = np.multiply(mx, xsize) + x # latitude vector

            outList.append(longVec)

        return outList



    def get_raster_data(self):

        outList = []

        for i in range(len(self.barracudaObject[0])):

            file = self.barracudaObject[4][i]
            print(file)
            arr = im.imread(file)

            outList.append(arr)

        return outList



    def change_time(self, start, stop, interval):

        for i in range(len(self.barracudaObject[0])):

            if isinstance(start, int) == True:
                start = np.repeat(start, len(self.barracudaObject[0]))
            if isinstance(stop, int) == True:
                stop = np.repeat(stop, len(self.barracudaObject[0]))
            if isinstance(interval, int) == True:
                interval = np.repeat(interval, len(self.barracudaObject[0]))

            times = np.arange(start[i], stop[i], interval[i])

            if len(times) == self.number_of_bands()[i]:

                self.barracudaObject[3][i] = times

            else:

                raise ValueError('length of time array does not equal the number of bands in the data set!')
                quit() # exit program and display message when no file names provided




# read in data set
########################################################################################################################
#paths to tif files
path1 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_1km.tif"
path2 = "/Users/pburnham/Documents/geospatialData/Carya_ovata/Carya_ovata_sim_disc_10km.tif"
#path3 = "/Users/pburnham/Documents/geospatialData/dayl_1981_rescaled.nc4"

data = [path1, path2]

ds = read_data(data)
########################################################################################################################


gdl = ds.extract_original_data()
epsg = ds.extract_epsg_code()
unit = ds.extract_units()
corners = ds.upper_left_corner()
size = ds.pixel_size()
bands = ds.number_of_bands()
ds.change_time(start = 0, stop = [101, 101], interval=1)
times = ds.extract_time()
dims = ds.get_raster_dimensions()
ranges = ds.get_data_range()
nodat = ds.get_nodata_value()
#array = ds.get_raster_data()
#arrays = ds.get_bands(min=1, max=2, rasters = [0])
lat = ds.get_latitude()
long = ds.get_longitude()


