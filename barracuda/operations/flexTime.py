def flex_time(cube):

    outCube = cube.extract_time()

    if "pandas.core.series" in str(type(outCube)):

        print("tr")








    else:
         print("Error! Time vector is not a date object. Add a date object to your cube and try again.")
         quit() # exit program and display message when no file names provided

    return outCube
