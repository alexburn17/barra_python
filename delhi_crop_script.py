import spacetimepy as st
from urllib.request import urlretrieve

# Download example datasets from GitHub
url = ("https://raw.githubusercontent.com/"
       "alexburn17/barra_python/main/demoData/")

files = ["LULC_1995.tif",
         "India_cropped-area_1km_2016.tif"]

for file in files:
    urlretrieve(url + file, file)

# Import raster files
data = st.read_data(files)

