# Recreate Figure C1 directly from saved Spacetime benchmark outputs.
# Place this script in barra_python or macstudio_comparison and run it
# in the same Python environment as the case study. No benchmark rerun.
from pathlib import Path
import json
import re
import numpy as np
from netCDF4 import Dataset
from osgeo import gdal
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# SETTINGS
here = Path(__file__).resolve().parent
folder = here if (here / "settings.json").exists() else here / "macstudio_comparison"
rep = 19
out = folder / "figure_C1"
out.mkdir(exist_ok=True)
settings = json.loads((folder / "settings.json").read_text())
files = settings["future_files"]
# Confirm that the actual source files were ordered January–December.
months = [re.search(r"tasmax_(\d{1,2})_", Path(f).name) for f in files]
if all(months) and [int(m.group(1)) for m in months] != list(range(1, 13)):
    raise ValueError("CHELSA source files are not in January–December order.")
jan_file = files[0]  # change this path if the source TIFF has been moved
print("January source:", jan_file)

# READ SAVED NETCDF CUBES
def read_cube(name):
    with Dataset(folder / f"{rep}_{name}.nc4") as ds:
        a = np.ma.asarray(ds.variables["value"][:], dtype=np.float32).filled(np.nan)
        a[(a == -9999) | ~np.isfinite(a)] = np.nan
        np.testing.assert_allclose(ds.variables["lon"][:],
                                   -74 + np.arange(96) / 12, atol=1e-5, rtol=0)
        np.testing.assert_allclose(ds.variables["lat"][:],
                                   48 - np.arange(72) / 12, atol=1e-5, rtol=0)
        return a

future = read_cube("spacetime_future")
past = read_cube("spacetime_past")
delta = read_cube("spacetime_delta")
projected = read_cube("spacetime_future_est")
reference = read_cube("gdal_future_est")

# NUMERICAL CHECKS (same tolerances as the manuscript)
def check(label, actual, expected):
    assert actual.shape == expected.shape, label
    assert np.array_equal(np.isfinite(actual), np.isfinite(expected)), label
    valid = np.isfinite(expected)
    assert valid.any(), label
    np.testing.assert_allclose(actual[valid], expected[valid], atol=1e-4, rtol=1e-6)
    error = np.abs(actual[valid].astype(float) - expected[valid].astype(float))
    print(f"{label}: PASS | {valid.sum():,} cells | max error = {error.max():.8g}")

# Independently calculate monthly differences and projected daily temperatures.
days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
monthly_past = np.stack([m.mean(axis=0)
                        for m in np.split(past, np.cumsum(days)[:-1])])
expected_delta = future - monthly_past
check("Monthly deltas", delta, expected_delta)
check("Projected daily temperatures", projected,
      past + np.repeat(expected_delta, days, axis=0))
check("Spacetime vs GDAL", projected, reference)

# READ ORIGINAL JANUARY CHELSA RASTER (PANEL A)
gdal.UseExceptions()
src = gdal.Open(jan_file)
band = src.GetRasterBand(1)

print("CHELSA:", np.nanmin(future), np.nanmax(future))
print("Daymet:", np.nanmin(past), np.nanmax(past))
print("Delta:", np.nanmin(delta), np.nanmax(delta))
print("Projected:", np.nanmin(projected), np.nanmax(projected))

def read_band(band, **kwargs):
    a = band.ReadAsArray(**kwargs).astype(np.float32)
    nd = band.GetNoDataValue()
    if nd is not None:
        a[a == nd] = np.nan
    a[(a == -9999) | ~np.isfinite(a)] = np.nan
    return a

# Verify panel B against an independent GDAL alignment of the original file.
aligned = gdal.Warp("", src, format="MEM", dstSRS="EPSG:4326",
                    outputBounds=(-74, 42, -66, 48), xRes=1/12, yRes=1/12,
                    targetAlignedPixels=True, dstNodata=-9999, resampleAlg="near")
check("Aligned January raster", future[0], read_band(aligned.GetRasterBand(1)))
# Downsample only the global panel for display, not for any numerical checks.
width = 2400
height = round(width * src.RasterYSize / src.RasterXSize)
a = read_band(band, buf_xsize=width, buf_ysize=height)
x, dx, rx, y, ry, dy = src.GetGeoTransform()
assert rx == ry == 0 and dx > 0 and dy < 0
extent = (x, x + src.RasterXSize * dx, y + src.RasterYSize * dy, y)
a = a * 0.1 - 273.15
b = future[0] * 0.1 - 273.15
c = b - monthly_past[0]
d = past[0] + c

# PLOT (same four-panel arrangement as the original Figure C1)
plt.rcParams.update({"font.size": 12, "axes.spines.top": False,
                     "axes.spines.right": False})
fig = plt.figure(figsize=(10, 9), layout="constrained")
gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1])
ax = fig.add_subplot(gs[0, :])
im = ax.imshow(a, extent=extent, cmap="viridis", interpolation="nearest")
ax.add_patch(Rectangle((-74, 42), 8, 6, fill=False, edgecolor="red", linewidth=1))
ax.set(title="A", xlabel="Longitude", ylabel="Latitude")
ax.title.set_position((0, 1)); ax.title.set_ha("left")
fig.colorbar(im, ax=ax, shrink=0.75, label="t_max (°C)")

# B and D share the same absolute temperature scale.
# C has a separate, zero-centered scale because it is a difference.
lo = min(np.nanmin(b), np.nanmin(d))
hi = max(np.nanmax(b), np.nanmax(d))
lim = max(float(np.nanmax(np.abs(c))), 0.01)
for j, (label, data) in enumerate(zip("BCD", [b, c, d])):
    ax = fig.add_subplot(gs[1, j])
    im = ax.imshow(data, extent=(-74, -66, 42, 48), interpolation="nearest",
                   cmap="viridis" if label == "C" else "viridis",
                   vmin=-lim if label == "C" else lo,
                   vmax=lim if label == "C" else hi)
    ax.set_title(label, loc="left")
    ax.set(xlabel="Longitude", xticks=[-74, -72, -70, -68, -66],
           yticks=[42, 44, 46, 48])
    ax.set_aspect(1 / np.cos(np.deg2rad(45)))
    ax.set_ylabel("Latitude" if j == 0 else "")
    fig.colorbar(im, ax=ax, orientation="horizontal", pad=0.10,
                 label="Δ t_max (°C)" if label == "C" else "t_max (°C)")

fig.savefig(out / "Figure_C1.pdf", bbox_inches="tight")
fig.savefig(out / "Figure_C1.png", bbox_inches="tight", dpi=300)
print("Saved figure to", out)
plt.show()
