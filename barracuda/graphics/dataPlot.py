def plotter(cube, type="space"):
    if type == "space":
        ds = cube.get_raster_data()
        df = ds.to_dataframe(thing)

#         fig = px.scatter_mapbox(, lat='Latitude',
#                                     lon='Longitude',
#                                     color='Abundance',
#                                     animation_frame="year",
#                                     range_color=(0, maxVal),
#                                     color_continuous_scale="Viridis",
#                                     opacity=0.8,
#                                 )
#         fig.update_layout(mapbox_style="carto-darkmatter", mapbox_zoom=4.5, mapbox_center = {"lat": 43, "lon": -74},)
#         fig.update_layout(margin={"r":0,"t":0,"l":20,"b":0},
#             plot_bgcolor="#252e3f",
#             paper_bgcolor="#252e3f",
#             font=dict(color="#7fafdf"),
#             #dragmode="lasso",
#             )
#
#
#         fig.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 200
#         fig.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = 200
#         fig.layout.coloraxis.showscale = True
#         fig.layout.sliders[0].pad.t = 10
#         fig.layout.updatemenus[0].pad.t= 10

    return df