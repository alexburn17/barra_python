import pandas as pd
import numpy as np
import xarray as xr


def cube_to_dataframe(cube):
    # load data
    ds = cube.get_data_array()

    if "list" in str(type(ds)):
        ds = ds[0]

    # if 3d or 4d data
    if cube.get_shapeval() == 4:

        df = ds.to_dataframe(name="value", dim_order=["lat", "lon", "variables", "time"])
        df = df.reset_index()
        df['variables'] = df['variables'].astype('category')

    else:

        if "numpy" in str(type(ds)):

            out = xr.DataArray(data=ds, dims=["lat", "lon", "time"], coords=dict(
                lon=(["lon"], cube.get_lon()[0]),
                lat=(["lat"], cube.get_lat()[0]),
                time=cube.get_time()[0]))

            df = out.to_dataframe(name="value", dim_order=["lat", "lon", "time"])

        else:
            df = ds.to_dataframe(name="value", dim_order=["lat", "lon", "time"])
            df = df.reset_index()


    return df
