import numpy as np
import netCDF4 as nc

def write_netcdf(cube, dataset, fileName, organizeFiles, vars=None, timeObj=None):

    if type(timeObj) == type(None):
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
    lons.units = cube.extract_units()
    lats.units = cube.extract_units()

    if "<class 'list'>" in str(type(timeObj)):
        time.units = "seconds since " + str(timeObj[0])
        #timeObj = np.array(timeObj).to_numpy()
        #print(type(timeObj[0]))
    else:
        time.units = "seconds since " + str(timeObj.to_numpy()[0])
        timeObj = timeObj.to_numpy()


    ds.variables['lat'][:] = cube.get_latitude()
    ds.variables['lon'][:] = cube.get_longitude()
    crs = ds.createVariable('spatial_ref', 'i4')
    crs.spatial_ref = cube.spatial_reference()


    # each file is a variable
    ############################################################################################
    if organizeFiles == "filestovar":

        for i in range(len(vars)):

            value = ds.createVariable(vars[i], 'f4', ('lat', 'lon', 'time',))
            value.code =  cube.extract_epsg_code()
            value.missing = cube.get_nodata_value()

            if "<class 'dict'>" in str(type(dataset)):
                ds.variables[vars[i]][:] = dataset[vars[i]]
            else:
                ds.variables[vars[i]][:] = dataset[i]


        if noTime == True:
            ds.variables['time'][:] = timeObj
        else:
            timeObj = nc.date2num(timeObj, time.units)
            ds.variables['time'][:] = timeObj #.to_numpy()
#             timedelta = timeObj-timeObj[0]
#             seconds = timedelta.astype('timedelta64[s]').astype(np.int32)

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





