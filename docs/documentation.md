
![Barracuda logo](/Users/pburnham/Desktop/barracudaDocumentation/barraLogo.jpg)


-----------------

# Barracuda Documentation



## Barracuda Object:
**Description:** Barracuda objects are the way datasets are passed between barracuda functions and data/metadata are extracted.		
**General output of methods:** A list of output objects of the length of the list of raster objects loaded by `read_data()`.

###`barracudaObj.methods():`		

* `extract_original_data()` - Extracts GDAL data object			
* `extract_epsg_code()` - extracts spatial reference system EPSG code				
* `extract_units()`	- extracts units of spatial grid	
* `upper_left_corner()`	- Extracts lat and long coords of the upper left corner	
* `number_of_bands()` - Extracts the number of bands		
* `change_time(start, stop, interval)` - Changes the time values associated with bands
	* start = (int or list)	of starting time/date/year 
	* start = (int or list)	of ending time/date/year
	* interval = (numeric) interval between times
* `extract_time()` - extracts time values (default = 0-N)		
* `get_raster_dimensions()` - Extracts raster x and y dimensions				
* `get_nodata_value()` - returns no data values		
* `get_raster_data()` - get full raster data set as numpy array		
* `get_bands(min=1, max=2, rasters = [0])` get subset of raster data as numpy array
	* min = (int >= 1) first raster band to extract
	* max = (int <= number of bands) last raster band to extract
	* rasters = (list) list of rasters (0-number of rasters) to pull from	 
* `get_latitude()` - get latitude values		
* `get_longitude()` - get longitude values		

```python
# extract raster data cube from barracuda object
dataArray = ds.get_raster_data()

```

## Barracuda Functions:
**Description:** Barracuda functions conduct scaling, plotting, writing and other tasks on barracuda objects.


### `read_data(data=None)`
* **Functionality:** Reads in one or multiple raster data files and prepares them for data extraction and/or use with other barracuda functions. 
* **Input:** data = list object containg file names of rasters 
* **Output:** barracuda dataset object
* **Additional Arguments:** None
* Example function call:

```python
# read in data set from raster files
ds = read_data(data=rasterList)

```


### `raster_align(data=None, resolution=None, SRS=None, noneVal=None)`
* **Functionality:** Sets input object to have same spatial reference system and resolution and alignment.
* **Input:** data = barracuda object as outputted by `read_data()` 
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


### `raster_trim(data=None)`
* **Functionality:** Trims datasets in the input object to have the same bounding box (i.e. spatial dimensionality).
* **Input:** data = aligned barracuda object as outputted by `data_align()` 
* **Output:** barracuda object trimmed to greatest common bounding box
* **Additional Arguments:** = None
* Example function call:

```python
dsTrimmed = raster_trim(data=barracudaObj)
``` 


### `cube_smasher(function = None, eq = None, fromFiles = False, **kwarg)`
* **Functionality:** Takes barracuda objects, files or numpy arrays scales and alings them and conducts mathmatical and funnctional opperations on them as specified.
* **Input:** data = barracuda object, numpy array, or file name
* **Output:** returns new barracuda object after opperations are completed
* **Additional Arguments:**
	* **function** = name of user specified function to pass to `cube_smasher()`
	* **eq** = (string) mathmatical equation to perform on data
	* **fromFiles** = (boolean) selects if input are from files or objects
	* **kwarg** = additional params to pass for user specified function if not using `eq` 
* Example function call:

```python
# mathmatical operations on two tif files
outputObj = cube_smasher(eq = "a + b ** c", a="file1.tif", b=file2.tif, c = 5, fromFiles = True)

# pass two files to np.nanmean function
outputObj = cube_smasher(function=np.nanmean, a=["file1.tif", b="file2.tif"], axis = 0, fromFiles = True)

# conduct mathmatical operation on two barracuda objects
outputObj = cube_smasher(eq = "a + b", a=obj1, b=obj2, fromFiles = False)
``` 




Note: These are broken for various reasons at the moment

### `plot_data(data, type, band, dataSet)`
* **Functionality:** Plots data sets as either a heatmap, time series plot
* **Input:** data = barracuda object
* **Output:** returns figures as a side effect
* **Additional Arguments:**
	* **type** = (char) selects type of plot to make
	* **band** = (int) selects band to plot
	* **dataSet** = (int) selects data set within object to plot 
* Example function call:

```python
plot_data(data=barracudaObj, type="heatMap", band=1, dataSet=0)
``` 

### `merge_data(data)`
* **Functionality:** Merges all datasets contained within barracuda object into one dataset.
* **Input:** data = aligned and trimmed barracuda object as outputted by `data_align()` and `raster_trim()` 
* **Output:** barracuda object with one dataset stacked from input datasets
* **Additional Arguments:** = None 
* Example function call:

```python
dsMerged = merge_data(data=barracudaObj)
``` 

### `write_data(data, outFile)`
* **Functionality:** Trims datasets in the input object to have the same bounding box (i.e. spatial dimensionality).
* **Input:** data = aligned barracuda object as outputted by `data_align()` 
* **Output:** barracuda object trimmed to greatest common bounding box
* **Additional Arguments:**
	* **outFile** = (char) name of outfile with prefered supported extension 
* Example function call:

```python
write_data(data=barracudaObj, outFile = "filename.ext")
``` 


## Example Workflow:

```python
import barracuda as bc

# input file names
file1 = "file1.tif"
file2 = "file2.tif"

# create list of data files
dataFiles = [file1, file2]

# create barracuda data set object
ds = bc.read_data(data=dataFiles)

# align rasters in ds
dsAligned = bc.raster_align(data=ds)

# trim rasters in dsAligned to same dimenions
# dsTrimmed = bc.raster_trim(data=dsAligned)

# return one data set as a stack of the two input files
dsMerged = bc.merge_data(data=dsTrimmed) 

# write new data to disk
bc.write_data(data=dsMerged, outFile = "mergedData.tif")

```


 


		