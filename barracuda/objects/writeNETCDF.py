import numpy as np
import netCDF4 as nc

def write_netcdf(cube, dataset, fileName):

    ds = nc.Dataset(fileName, 'w', format='NETCDF4')

    # inmtialize vars by creating dimensions
    time = ds.createDimension('time', len(cube.extract_time())) # no time var in this case
    lat = ds.createDimension('lat', cube.get_raster_dimensions()[1])
    lon = ds.createDimension('lon', cube.get_raster_dimensions()[0])

    # create variables in the data set
    times = ds.createVariable('time', 'f4', ('time',))
    lats = ds.createVariable('lat', 'f4', ('lat',))
    lons = ds.createVariable('lon', 'f4', ('lon',))
    value = ds.createVariable('value', 'f4', ('lat', 'lon', 'time',))
    #value.units = 'My Units'
    lons.units = "degrees"
    lats.units = "degrees"
    value.code =  cube.extract_epsg_code()
    value.missing = cube.get_nodata_value()

    # create the main variables
    ds.variables['value'][:] = dataset
    ds.variables['lat'][:] = cube.get_latitude()
    ds.variables['lon'][:] = cube.get_longitude()
    ds.variables['time'][:] = cube.extract_time()

    crs = ds.createVariable('spatial_ref', 'i4')
    crs.spatial_ref = cube.extract_original_data().GetProjection()






    return ds

    ds.close()





