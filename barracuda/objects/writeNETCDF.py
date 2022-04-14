import numpy as np
import netCDF4 as nc

def write_netcdf(cube, dataset, fileName, organizeFiles, vars=None, timeObj=None):

    if timeObj == None:
        timeObj = np.arange(dataset[0].shape[2])
        noTime = True
    else:
        noTime = False

    ds = nc.Dataset(fileName, 'w', format='NETCDF4')

    # inmtialize vars by creating dimensions
    time = ds.createDimension('time', len(timeObj)) # no time var in this case
    lat = ds.createDimension('lat', cube.get_raster_dimensions()[1])
    lon = ds.createDimension('lon', cube.get_raster_dimensions()[0])

    # create variables in the data set
    time = ds.createVariable('time', 'float64', ('time',))
    lats = ds.createVariable('lat', 'f4', ('lat',))
    lons = ds.createVariable('lon', 'f4', ('lon',))


    #value.units = 'My Units'
    lons.units = "degrees"
    lats.units = "degrees"
    time.units = "seconds since " + str(timeObj[0])

    ds.variables['lat'][:] = cube.get_latitude()
    ds.variables['lon'][:] = cube.get_longitude()
    crs = ds.createVariable('spatial_ref', 'i4')
    crs.spatial_ref = cube.extract_original_data().GetProjection()




    # each file is a variable
    ############################################################################################
    if organizeFiles == "filestovar":

        for i in range(len(vars)):

            value = ds.createVariable(vars[i], 'f4', ('lat', 'lon', 'time',))
            value.code =  cube.extract_epsg_code()
            value.missing = cube.get_nodata_value()

            ds.variables[vars[i]][:] = dataset[i]

        if noTime == True:
            ds.variables['time'][:] = timeObj
        else:

            timeObj = nc.date2num(timeObj, time.units)
            ds.variables['time'][:] = timeObj
    ############################################################################################


    # all files are times and must be stacked into one 3d cube
    ############################################################################################
    if organizeFiles == "stack":

        value = ds.createVariable('value', 'f4', ('lat', 'lon', 'time',))
        value.code =  cube.extract_epsg_code()
        value.missing = cube.get_nodata_value()

        # create the main variables
        ds.variables['value'][:] = dataset

        if noTime == True:
            ds.variables['time'][:] = timeObj
        else:
            timeObj = nc.date2num(timeObj, time.units)
            ds.variables['time'][:] = timeObj #.to_numpy()
    ############################################################################################

    return ds

    ds.close()





