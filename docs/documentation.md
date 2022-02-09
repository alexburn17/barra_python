
![Barracuda logo](/Users/pburnham/Desktop/barracudaDocumentation/barraLogo.jpg)


-----------------

# Barracuda Documentation



### Barracuda Object:
Barracuda object



### read_data(data=None)
* **Functionality:** Reads in one or multiple raster data files and prepares them for data extraction and/or use with other barracuda functions. 
* **Input:** data = list object containg file names of rasters 
* **Output:** barracuda dataset object
* **Additional Arguments:** None
* Example function call:

```python
# read in data set from raster files
ds = read_data(data=rasterList)

```


### raster_align(data=None, resolution=None, SRS=None, noneVal=None)
* **Input:** data = barracuda object as outputted by read_data() 
* **Output:** aligned and rescaled barracuda dataset object
* **Additional Arguments:** 
	* **resolution** = (numeric) intended grid size of the outputted data set in either degrees or meters depending on the spatial reference system in use.
		* **Default value:** largest resolution in data set in input barracuda object
	* **SRS** = (int) intended 4-digit spatial reference system code that all data sets in the outputted barracuda object will use.
		* **Default value:** EPSG of first data set in input object
	* **noneVal** = (numeric) no data value to be used by all datasets in the outputted barracuda object.
		* **Default value:** no data value of first data set in input barracuda object
* Example function call:

```python
dsAligned = raster_align(data=barracudaObj, resolution=.08, SRS=4326, noneVal=-9999)
``` 


### raster_trim(data=None)
* **Input:** data = aligned barracuda object as outputted by data_align() 
* **Output:** barracuda object trimmed to greatest common bounding box
* **Additional Arguments:** = None 
* Example function call:

```python
dsAligned = raster_trim(data=barracudaObj)
``` 







Note: These are non-functioning at the moment



		