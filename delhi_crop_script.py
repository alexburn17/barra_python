import os
import spacetimepy as st
from urllib.request import urlretrieve



import inspect
import importlib.metadata
import plotly

print("Spacetime version:", importlib.metadata.version("spacetimepy"))
print("Plotly version:", plotly.__version__)
print("Package location:", st.__file__)

print(inspect.getsource(
    st.plot_cube.__globals__["plot_spatial"]
))


import sys

print(sys.executable)
print(st.__file__)



# BRING IN FILES
##################################################
url = ("https://raw.githubusercontent.com/"
       "alexburn17/barra_python/main/demoData/")

files = ["LULC_1995.tif", "India_cropped-area_1km_2016.tif"]

# if files exist locally, do not download them again
for file in files:
    if not os.path.exists(file):
        urlretrieve(url + file, file)

# BEGIN SPACETIME SCRIPT
##################################################

# read files in
data = st.read_data(files)

# Query the original raster attributes
print(data.get_dims())
print(data.get_epsg_code())
print(data.get_units())
print(data.get_nodata_value())

# Spatially align and crop rasters to Delhi
aligned = st.raster_align(
    data=data, SRS=4326, resolution=0.001,
    algorithm="near", noneVal=127, method="corners",
    ul=[76.84, 28.88], lr=[77.35, 28.40]
)

# Construct a multivariable cube
cube = st.make_cube(
    data=aligned, fileName="Delhi.nc4",
    organizeFiles="filestovar",
    organizeBands="bandstotime",
    varNames=["LULC_1995", "CropCover_2016"]
)

# Query the resulting cube attributes
print(cube.get_dims())
print(cube.get_epsg_code())
print(cube.get_units())
print(cube.get_nodata_value())
print(cube.get_var_names())

# Visualize the two variables
st.plot_cube(cube=cube, plot_type="space", variable="LULC_1995")