
![spacetime logo](/Users/pburnham/Desktop/barracudaDocumentation/barraLogo.jpg)


-----------------

# Spacetime Documentation

The main objective of the spacetime python is to make tasks like loading, rescaling, merging, and conducting mathmatical operations on spatiotemporal (or other D-dimensional data sets) easier for the user by providing a set of concise yet powerful functions. Spacetime opperations utilize a cube-like structure for all data sets that makes storing and manipulating large D-dimensional datasets more efficient. For scientists working with spatiotemporal data (such as climate or weather data sets) barracuda is an ideal platform that allows the user to focus on the science rather than the coding. Barracuda is in the beta stage (version number = 0.0.1) and additional functionality will be added on a regular basis. The current functionality of barracuda is below:


## Spacetime Objects:


###`fileObj.methods():`
**Description:**  File objects are the output of the `read_data()` fucntion. They are essentially a list object of all the raster files that were read in. All methods of a file object result in a list of outputs (one for each raster in the object). File objects can contain rasters of various scales, time lengths, and sizes. The functions `raster_scale()` and `raster_align()` may be used on file objects to return a file object that contains aligned and trimmed rasters.		
**General output of methods:** A list of output objects of the length of the list of raster objects loaded by `read_data()`.		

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
# extract list of raster data cubes from file object
dataArray = ds.get_raster_data()

```




###`cubeObj.methods():`
**Description:**  Cube objects are the main operational unit in the spacetime package. Cube objects are cleaned, aligned D-dimensioal cube-liek datasets that minamally contain a data cube, a time dimension, and latitude and longitude (y, x) dimensions. They are the output of the `make_cube()` function. Cube objects can be passed to the `raster_scale()` and `raster_align()` functions to be further dimensionally reshaped. Additionally, cube objects may be passed to functions like `cube_smasher()` to be opperated on mathmatically or functionally.
**General output of methods:** The associated value for the cube object as specified by the method.		

* `extract_original_data()` - Extracts netCDF4 data object			
* `extract_epsg_code()` - extracts spatial reference system EPSG code				
* `extract_units()`	- extracts units of spatial grid	
* `upper_left_corner()`	- Extracts lat and long coords of the upper left corner	
* `number_of_bands()` - Extracts the number of bands		
* `extract_time(resolution)` - extracts time values
	* resolution = resolution of extracted time as a character string ("year", "month", "day")  			
* `get_raster_dimensions()` - Extracts raster x and y dimensions				
* `get_nodata_value()` - returns no data values		
* `get_raster_data(variables)` - get full raster data set as numpy array or dictionary of numpy arrays for each variable if object was created with the "filestovar" option.
	* variables = selects variables to return if cube was created with the "filestovar" option. Takes a list of character string variable names. 				 
* `get_latitude()` - get latitude values		
* `get_longitude()` - get longitude values		

```python
# extract latitude dimension from cube object
lat = ds.get_latitude()

```





## spacetime Functions:
**Description:** spacetime functions conduct scaling, plotting, writing and other tasks on spacetime objects.


### `read_data(data=None)`
* **Functionality:** Reads in one or multiple raster data files and prepares them for data extraction and/or use with other spacetime functions. 
* **Input:** data = list object containg file names of rasters 
* **Output:** file object
* **Additional Arguments:** None
* Example function call:

```python
# read in data set from raster files
ds = read_data(data=rasterList)

```

### `make_cube(data, outFile)`
* **Functionality:** Writes input objects as a cd4 file to disk and returns a virtualized cube object. **Note: for larger datasets, the writing of the cube to disk may take a few minutes**
* **Input:** data = file or cube object
* **Output:** cube object
* **Additional Arguments:**
	* **outFile** = (char) name of outfile with prefered supported extension. 
	* **organizeFiles** = how files are organized in cube (chr).
		* "stack" stacks all files along the time dimension
		* "filestovar" creates a higher dimensional cube where each cube is a different variable. 	
	* **varNames** = a list of character strings that are the variable names for each file if the "filestovar" option is selected 
	* **timeObj** = A time object created by `cube_time()` of the desired time length. If not specified, time defaults to integers 0 to length of cube stack.
* Example function call:

```python
make_cube(data = trimmed, fileName = "test.nc4", organizeFiles = "stack", varNames = ["SpA","SpB"], timeObj = yearObj)
``` 



### `raster_align(data=None, resolution=None, SRS=None, noneVal=None)`
* **Functionality:** Sets input object to have same spatial reference system and resolution and alignment.
* **Input:** data = file object as outputted by `read_data()` or cube object as outputted by `make_cube()`. 
* **Output:** aligned and rescaled cube or file objects
* **Additional Arguments:** 
	* **resolution** = (numeric) intended grid size of the outputted data set in either degrees or meters depending on the spatial reference system in use.
		* **Default value:** largest resolution in data set in input spacetime object
	* **SRS** = (int) intended 4-digit spatial reference system code that all data sets in the outputted spacetime object will use.
		* **Default value:** EPSG of first data set in input object
	* **noneVal** = (numeric) no data value to be used by all datasets in the outputted spacetime object.
		* **Default value:** no data value of first data set in input spacetime object
* Example function call:

```python
dsAligned = raster_align(data=fileObj, resolution=.08, SRS=4326, noneVal=-9999)
``` 


### `raster_trim(data=None)`
* **Functionality:** Trims datasets in the input object to have the same bounding box (i.e. spatial dimensionality).
* **Input:** data = aligned file or cube object as outputted by `data_align()` 
* **Output:** file or cube object trimmed to greatest common bounding box
* **Additional Arguments:** = None
* Example function call:

```python
dsTrimmed = raster_trim(data=cubeObj)
``` 


### `cube_time(start, length, scale)`
* **Functionality:** Creates a time object that is a vector of a desired lenghth of dates or times.
* **Inputs:** 
	* **start** = starting date (chr)
	* **length** = length of desired time vector (int)
	* **scale** = resolution of time vector (chr) options are: "year", "month", "day", "hour", "minute" or "second"
* **Output:** file or cube object trimmed to greatest common bounding box
* **Additional Arguments:** = None
* Example function call:

```python
yearObj = cube_time(start="2000", length=202, scale = "year")
``` 

### `scale_time(cube, scale, method)`
* **Functionality:** Summarizes a cube by some method at a temporal scale of the user's choosing.
* **Inputs:** 
	* **cube** = a spacetime cube object
	* **scale** = the temporal scale the cube is to be summarized upon ("day", "month", "year")
	* **method** = the summary method options are: "mean", "max", "min", "median"
* **Output:** a new cube object with rescaled time
* **Additional Arguments:** = None
* Example function call:

```python
st.scale_time(cube=ds, scale="month", method="max")
``` 



### `cube_smasher(function = None, eq = None, fromFiles = False, **kwarg)`
* **Functionality:** Takes cube objects, files or numpy arrays, scales and alinges them, then conducts mathmatical and functional opperations on them as specified.
* **Input:** data = cube object, numpy array, or file name
* **Output:** returns new cube object after opperations are completed
* **Additional Arguments:**
	* **function** = name of user specified function to pass to `cube_smasher()`
	* **eq** = (string) mathmatical equation to perform on data
	* **fromFiles** = (boolean) selects if input are from files or objects
	* **kwarg** = additional params to pass for user specified function if not using `eq` 
* Example function call:

```python
# mathmatical operations on two tif files
outputCube = cube_smasher(eq = "a + b ** c", a="file1.tif", b=file2.tif, c = 5, fromFiles = True)

# pass two files to np.nanmean function
outputCube = cube_smasher(function=np.nanmean, a=["file1.tif", b="file2.tif"], axis = 0, fromFiles = True)

# conduct mathmatical operation on two cube objects
outputCube = cube_smasher(eq = "a + b", a=obj1, b=obj2, fromFiles = False)
``` 




Note: These are broken for various reasons at the moment

### `plot_data(data, type, band, dataSet)`
* **Functionality:** Plots data sets as either a heatmap, time series plot
* **Input:** data = cube object
* **Output:** returns figures as a side effect
* **Additional Arguments:**
	* **type** = (char) selects type of plot to make
	* **band** = (int) selects band to plot
	* **dataSet** = (int) selects data set within object to plot 
* Example function call:

```python
plot_data(data=cubeObj, type="heatMap", band=1, dataSet=0)
``` 

### `merge_data(data)`
* **Functionality:** Merges cube objects into one output cube
* **Input:** data = aligned and trimmed cube objects as outputted by `data_align()` and `raster_trim()` 
* **Output:** cube object with one dataset stacked from input datasets
* **Additional Arguments:** = None 
* Example function call:

```python
dsMerged = merge_data(data=cubeObj)
``` 



## Example Workflow:

```python
import spacetime as sp

# input file names
file1 = "file1.tif"
file2 = "file2.tif"

# create list of data files
rasterFiles = [file1, file2]

# create spacetime file object
ds = sp.read_data(data=rasterFiles)

# align rasters in ds
dsAligned = sp.raster_align(data=ds)

# trim rasters in dsAligned to same dimenions
# dsTrimmed = sp.raster_trim(data=dsAligned)

# return a cube object as a stack of all rasters in dsTrimmed
cubeObj = sp.make_cube(data=dsTrimmed) 

```


 


		