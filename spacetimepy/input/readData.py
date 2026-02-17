from spacetimepy.objects.fileObject import file_object
from osgeo import gdal, osr
import xarray as xr
import numpy as np
import os

def read_data(dataList=None, nc_var=None):
    """
    Read raster or NetCDF files into a spacetimepy file_object.
    NetCDF variables are wrapped in a GDAL-like lazy-loading interface.
    """

    class GDALLikeNC:
        """GDAL-like wrapper for NetCDF variables"""

        def __init__(self, nc_path, var_name):
            self.nc_path = nc_path
            self.var_name = var_name

            # Lazy open via xarray/dask
            self.ds = xr.open_dataset(nc_path, engine="netcdf4", chunks={"time": 1})
            self.var = self.ds[var_name]
            self.RasterCount = self.var.shape[0]

            # Coordinates
            lat = self.ds['lat'].values
            lon = self.ds['lon'].values

            # GDAL-style geotransform
            if lon.ndim == 1:
                dx = float(lon[1] - lon[0])
                dy = float(lat[1] - lat[0])
                xmin = float(lon.min())
                ymax = float(lat.max())
                ncols = len(lon)
                nrows = len(lat)
            else:
                dx = float(np.mean(np.diff(lon[0, :])))
                dy = float(np.mean(np.diff(lat[:, 0])))
                xmin = float(np.min(lon))
                ymax = float(np.max(lat))
                ncols = lon.shape[1]
                nrows = lat.shape[0]

            self.gt = (xmin, dx, 0.0, ymax, 0.0, -abs(dy))
            self.RasterXSize = ncols  # GDAL attribute
            self.RasterYSize = nrows  # GDAL attribute

        # --- GDAL-like methods ---
        def ReadAsArray(self, time_slice=None, lat_slice=None, lon_slice=None):
            """Return a numpy array; optionally subset along dimensions."""
            var_sel = self.var
            if time_slice is not None:
                var_sel = var_sel.isel(time=time_slice)
            if lat_slice is not None:
                var_sel = var_sel.isel(lat=lat_slice)
            if lon_slice is not None:
                var_sel = var_sel.isel(lon=lon_slice)
            return var_sel.values

        def GetGeoTransform(self):
            return self.gt

        def GetProjection(self):
            """WKT with proper EPSG authority (WGS84)"""
            return ('GEOGCS["WGS 84",'
                    'DATUM["WGS_1984",'
                    'SPHEROID["WGS 84",6378137,298.257223563]],'
                    'PRIMEM["Greenwich",0],'
                    'UNIT["degree",0.0174532925199433],'
                    'AUTHORITY["EPSG","4326"]]')

        def GetRasterBand(self, idx):
            """Pseudo-GDAL band (1-indexed)"""
            class Band:
                def __init__(self, arr):
                    self.arr = arr
                def ReadAsArray(self):
                    return self.arr
                def GetMaximum(self):
                    return float(np.max(self.arr))
                def GetMinimum(self):
                    return float(np.min(self.arr))
                def GetNoDataValue(self):
                    return None
            arr = self.ReadAsArray()[idx-1]  # 1-indexed
            return Band(arr)

        def to_gdal_memory(self, time_slice=None, lat_slice=None, lon_slice=None):
            """Convert a subset to in-memory GDAL dataset"""
            arr = self.ReadAsArray(time_slice=time_slice, lat_slice=lat_slice, lon_slice=lon_slice)
            mem_driver = gdal.GetDriverByName("MEM")

            if arr.ndim == 2:
                y, x = arr.shape
                band_count = 1
                arr = arr[np.newaxis, :, :]
            elif arr.ndim == 3:
                band_count = arr.shape[0]
                y, x = arr.shape[1:]
            else:
                raise ValueError("Array must be 2D or 3D")

            ds_mem = mem_driver.Create("", x, y, band_count, gdal.GDT_Float32)
            ds_mem.SetGeoTransform(self.gt)
            ds_mem.SetProjection(self.GetProjection())

            for i in range(band_count):
                ds_mem.GetRasterBand(i + 1).WriteArray(arr[i])

            return ds_mem

    # --- Main loop ---
    fileData = []
    fileSize = []

    for f in dataList:
        ext = f.split('.')[-1].lower()
        if ext in ('nc', 'nc4'):
            ds_nc = GDALLikeNC(f, nc_var)
            fileData.append(ds_nc)
        else:
            ds_raster = gdal.Open(f)
            fileData.append(ds_raster)

        fileSize.append(os.path.getsize(f) * 0.000001)  # MB

    # --- Lazy get_data_array ---
    # Overwrite get_data_array to avoid loading huge 3D arrays
    fo = file_object(fileData, fileSize)
    def lazy_get_data_array(self):
        """Return list of lazy arrays (only loads when called)."""
        outList = []
        for obj in self.spacetimepyObject[0]:
            try:
                arr = obj.ReadAsArray()
            except AttributeError:
                # real GDAL raster
                band_count = obj.RasterCount
                temp = []
                for i in range(band_count):
                    temp.append(obj.GetRasterBand(i+1).ReadAsArray())
                arr = np.stack(temp, axis=0)
            outList.append(arr)
        return outList
    fo.get_data_array = lazy_get_data_array.__get__(fo)
    return fo

# def read_data(dataList=None):

    

#     fileData = []
#     fileSize = []

#     for i in range(len(dataList)):
#         fileData.append(gdal.Open(dataList[i]))
#         fileSize.append(os.path.getsize(dataList[i]) * 0.000001)

#     ds = file_object(fileData, fileSize)

#     return ds