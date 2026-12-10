
########################################################################################################################
# Spacetime computational benchmark: resolution and resampling sweeps
# Compare GDAL, Rasterio and Spacetime using identical raster inputs, output bounds, CRS,
# pixel sizes, resampling algorithms and GDAL cache limits.
# Each trial uses a fresh Python process. Runtime includes opening, alignment
# and reading all aligned pixels; imports and output validation are excluded.
# Peak RSS is the OS-reported process high-water mark (including imports).
# Output raster arrays are held in memory in all three implementations. No raster
# outputs or NetCDF cubes are written. Only benchmark CSV/JSON records are saved.
# Python 3.9+, macOS/Linux. Edit the settings below and press Run in PyCharm.
########################################################################################################################

import csv
from contextlib import ExitStack
from itertools import permutations
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import resource
import subprocess
import sys
import tempfile
import time as t
from types import SimpleNamespace

# benchmark settings (edit these before running)
########################################################################################################################


input_files = [
    "/Users/pburnham/Documents/geospatialData/chelsa_data/max_future/CHELSA_gfdl-esm4_r1i1p1f1_w5e5_ssp585_tasmax_04_2011_2040_norm.tif"
]


# Output extent: [xmin, ymin, xmax, ymax] in EPSG:4326.
# Example extent for an initial test; replace with the original study extent.
bounds = [-74, 44, -73.5, 44.5]

# Pixel size sequences (degrees). Edit each list independently.
# These are the proposed sequences from the previous driver, not verified
# against the original sweep script. Use [] to omit a group.
base1 = [0.0001, 0.001, 0.01, 0.1, 1.0]
base5 = [0.00005, 0.0005, 0.005, 0.05, 0.5]
native = [1/12000, 1/1200, 1/120, 1/12, 5/6]

# Resampling algorithms: remove any that you do not want to test.
algorithms = ["average", "lanczos", "near"]

replicates = 3
machine = "mac_studio"  # change to "macbook_pro" on the other machine
output = "resolution_sweep_macstudio_3libraries.csv"  # choose a new name for each run

# Memory and execution settings (identical for all three libraries).
cache_mib = 256
max_array_gib = 2  # estimated output arrays, NOT a hard process memory limit
timeout = 3600     # seconds per individual worker
seed = 42

########################################################################################################################
# Benchmark implementation (no edits needed below this line)
########################################################################################################################

ALGORITHMS = ["average", "lanczos", "near"]
LIBRARIES = ["GDAL", "Rasterio", "Spacetime"]
GIB = 1024 ** 3


def peak_rss_bytes():
    # macOS reports bytes; Linux reports KiB.
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(value if sys.platform == "darwin" else value * 1024)


def dataset_signature(ds, array, library):
    # Outside the timed and measured interval; no large comparison arrays.
    import numpy as np
    if not array.flags.c_contiguous:
        array = np.ascontiguousarray(array)
    if library == "Rasterio":
        nodata = list(ds.nodatavals)
        transform = list(ds.transform.to_gdal())
        projection = ds.crs.to_wkt() if ds.crs else ""
    else:
        nodata = [ds.GetRasterBand(i+1).GetNoDataValue() for i in range(ds.RasterCount)]
        transform = list(ds.GetGeoTransform())
        projection = ds.GetProjection()
    nodata = ["NaN" if isinstance(v, float) and math.isnan(v) else v for v in nodata]
    return dict(shape=list(array.shape), dtype=str(array.dtype),
                transform=transform, projection=projection,
                nodata=nodata, sha256=hashlib.sha256(memoryview(array).cast("B")).hexdigest())


def worker(config):
    import psutil
    import numpy as np
    from importlib.metadata import version, PackageNotFoundError

    library = config["library"]
    if library == "Rasterio":
        # Do not import osgeo here: it would inflate Rasterio's baseline.
        import rasterio as rio
        from rasterio.vrt import WarpedVRT
        from rasterio.enums import Resampling
        from rasterio.transform import Affine
        runtime_version = rio.__gdal_version__
        rasterio_version = rio.__version__
    else:
        from osgeo import gdal
        if library == "Spacetime":
            import spacetimepy as st
        gdal.UseExceptions()
        gdal.SetCacheMax(config["cache_mib"] * 1024 ** 2)
        runtime_version = gdal.VersionInfo("RELEASE_NAME")
        rasterio_version = ""

    process = psutil.Process()
    xmin, ymin, xmax, ymax = config["bounds"]
    resolution = config["resolution"]
    algorithm = config["algorithm"]

    # Keep source and VRT handles alive through measurement in all workflows.
    with ExitStack() as stack:
        if library == "Rasterio":
            stack.enter_context(rio.Env(GDAL_CACHEMAX=config["cache_mib"] * 1024 ** 2))

        baseline = process.memory_info().rss
        peak_before = peak_rss_bytes()
        start_time = t.perf_counter()

        # 1. Open source raster(s).
        if library == "Spacetime":
            data = st.read_data(config["inputs"])
        elif library == "Rasterio":
            data = [stack.enter_context(rio.open(path)) for path in config["inputs"]]
        else:
            data = [gdal.Open(path) for path in config["inputs"]]
        peak_open = peak_rss_bytes()

        # 2. Construct aligned virtual raster(s).
        if library == "Spacetime":
            aligned = st.raster_align(data=data, SRS=4326, resolution=resolution,
                                      method="corners", ul=[xmin, ymax], lr=[xmax, ymin],
                                      algorithm=algorithm, noneVal=config["nodata"])
            datasets = aligned.get_GDAL_data()
        elif library == "Rasterio":
            # Match GDAL targetAlignedPixels: snap bounds outward to the
            # resolution grid, then derive integer dimensions.
            left = math.floor(xmin / resolution) * resolution
            bottom = math.floor(ymin / resolution) * resolution
            right = math.ceil(xmax / resolution) * resolution
            top = math.ceil(ymax / resolution) * resolution
            width = round((right - left) / resolution)
            height = round((top - bottom) / resolution)
            transform = Affine(resolution, 0, left, 0, -resolution, top)
            resampling = {"near": Resampling.nearest, "average": Resampling.average,
                          "lanczos": Resampling.lanczos}[algorithm]
            options = dict(crs="EPSG:4326", transform=transform, width=width,
                           height=height, resampling=resampling, tolerance=0.125)
            if config["nodata"] is not None:
                options["nodata"] = config["nodata"]
            datasets = [stack.enter_context(WarpedVRT(ds, **options)) for ds in data]
        else:
            datasets = []
            for ds in data:
                options = dict(format="VRT", dstSRS="EPSG:4326", targetAlignedPixels=True,
                               xRes=resolution, yRes=resolution, outputBounds=config["bounds"],
                               resampleAlg=algorithm)
                if config["nodata"] is not None:
                    options["dstNodata"] = config["nodata"]
                datasets.append(gdal.Warp("", ds, **options))
        peak_align = peak_rss_bytes()

        # 3. Force actual raster processing and retain all output arrays in RAM.
        if library == "Spacetime":
            arrays = aligned.get_data_array()
        elif library == "Rasterio":
            # GDAL's single-band ReadAsArray returns a 2-D array, so match it.
            arrays = [ds.read(1) if ds.count == 1 else ds.read() for ds in datasets]
        else:
            arrays = [ds.ReadAsArray() for ds in datasets]

        seconds = t.perf_counter() - start_time
        peak_after = peak_rss_bytes()
        end_rss = process.memory_info().rss

        if len(arrays) != len(config["inputs"]) or any(a is None for a in arrays):
            raise RuntimeError("One or more aligned arrays could not be read")
        signatures = [dataset_signature(ds, a, library) for ds, a in zip(datasets, arrays)]
        try:
            st_version = version("spacetimepy")
        except PackageNotFoundError:
            st_version = "unknown"
        return dict(seconds=seconds, peak_rss_gib=peak_after/GIB,
                    baseline_rss_gib=baseline/GIB, pre_run_peak_rss_gib=peak_before/GIB,
                    peak_after_open_gib=peak_open/GIB, peak_after_align_gib=peak_align/GIB,
                    end_rss_gib=end_rss/GIB, peak_minus_baseline_gib=max(0, peak_after-baseline)/GIB,
                    output_bytes=sum(a.nbytes for a in arrays), signatures=signatures,
                    gdal_version=runtime_version, rasterio_version=rasterio_version,
                    numpy_version=np.__version__, spacetime_version=st_version,
                    spacetime_path=st.__file__ if library == "Spacetime" else "")


def probe_inputs(inputs):
    # Metadata only; run separately from all timed workers.
    from osgeo import gdal
    gdal.UseExceptions()
    sizes = []
    nodata = None
    for i, path in enumerate(inputs):
        ds = gdal.Open(path)
        if ds.RasterCount == 0:
            raise ValueError("No raster bands; specify a raster file, not a subdataset container: " + path)
        if i == 0:
            nodata = ds.GetRasterBand(1).GetNoDataValue()
        # GDAL ReadAsArray reads a common array dtype. Use a conservative size
        # estimate (largest band type, rounded up; minimum 8 bytes per cell).
        max_bytes = max(math.ceil(gdal.GetDataTypeSize(ds.GetRasterBand(b+1).DataType)/8)
                        for b in range(ds.RasterCount))
        sizes.append(ds.RasterCount * max(8, max_bytes))
        ds = None
    return sum(sizes), nodata


def estimated_array_bytes(bounds, resolution, bytes_per_cell):
    xmin, ymin, xmax, ymax = bounds
    # Upper estimate for targetAlignedPixels, allowing rounding at boundaries.
    width = math.ceil((xmax-xmin)/resolution) + 2
    height = math.ceil((ymax-ymin)/resolution) + 2
    return width * height * bytes_per_cell


def run_worker(config, timeout):
    with tempfile.TemporaryDirectory(prefix="spacetime_sweep_") as folder:
        config_path = Path(folder)/"config.json"
        result_path = Path(folder)/"result.json"
        config_path.write_text(json.dumps(config))
        # No shell; use the same Python executable and environment as the driver.
        cmd = [sys.executable, str(Path(__file__).resolve()), "--worker", str(config_path), str(result_path)]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"status": "failed", "error": "Worker timed out"}
        if result.returncode != 0 or not result_path.exists():
            return {"status": "failed", "error": (result.stderr or result.stdout or
                    "Worker exit code " + str(result.returncode))[-1800:]}
        output = json.loads(result_path.read_text())
        output["status"] = "ok"
        return output


def compare_signatures(a, b):
    # Compare exact pixel bytes, dtype, shape and NoData; use a tiny tolerance
    # for geotransform rounding and semantic CRS comparison (WKT can differ).
    # Only the parent imports osr; no effect on measured worker memory.
    from osgeo import osr
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if any(x[k] != y[k] for k in ("shape", "dtype", "nodata", "sha256")):
            return False
        if not all(math.isclose(i, j, rel_tol=0, abs_tol=1e-10)
                   for i, j in zip(x["transform"], y["transform"])):
            return False
        if x["projection"] != y["projection"]:
            if not x["projection"] or not y["projection"]:
                return False
            left, right = osr.SpatialReference(), osr.SpatialReference()
            left.ImportFromWkt(x["projection"])
            right.ImportFromWkt(y["projection"])
            left.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
            right.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
            if not left.IsSame(right):
                return False
    return True


def main():
    # Keep configuration local to this script; no command-line options needed.
    args = SimpleNamespace(input=input_files, bounds=bounds, base1=base1,
                           base5=base5, native=native, replicates=replicates,
                           algorithms=algorithms, cache_mib=cache_mib,
                           max_array_gib=max_array_gib, timeout=timeout,
                           seed=seed, machine=machine, output=output)
    if sys.platform not in ("darwin", "linux"):
        raise ValueError("Peak RSS measurement is implemented for macOS and Linux only")
    xmin, ymin, xmax, ymax = args.bounds
    if not (-180 <= xmin < xmax <= 180 and -90 <= ymin < ymax <= 90):
        raise ValueError("Bounds must be ordered longitude/latitude values in EPSG:4326")
    if args.replicates < 1 or args.cache_mib < 1 or args.max_array_gib <= 0 or args.timeout <= 0:
        raise ValueError("Replicates, cache, memory cap and timeout must be positive")
    inputs = [str(Path(p).expanduser().resolve(strict=True)) for p in args.input]
    if not inputs:
        raise ValueError("Provide at least one input raster")
    sequences = {"1": args.base1, "5": args.base5, "native": args.native}
    if not any(sequences.values()):
        raise ValueError("Provide at least one pixel size in the settings")
    if not args.algorithms or any(a not in ALGORITHMS for a in args.algorithms):
        raise ValueError("Choose one or more algorithms from average, lanczos, near")
    if len(args.algorithms) != len(set(args.algorithms)):
        raise ValueError("Duplicate algorithms")
    if any(not math.isfinite(v) or v <= 0 for seq in sequences.values() for v in seq):
        raise ValueError("Pixel sizes must be finite and positive")
    if any(len(seq) != len(set(seq)) for seq in sequences.values()):
        raise ValueError("Duplicate pixel sizes within a sequence")
    bytes_per_cell, nodata = probe_inputs(inputs)
    output_path = Path(args.output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path = output_path.with_suffix(".json")
    if output_path.exists() or metadata_path.exists():
        raise ValueError("Output CSV or JSON already exists; choose a new output filename in the settings")
    metadata = dict(machine=args.machine, python=sys.version, platform=platform.platform(),
                    architecture=platform.machine(), inputs=inputs, bounds=args.bounds,
                    sequences=sequences, algorithms=args.algorithms, replicates=args.replicates,
                    cache_mib=args.cache_mib, max_array_gib=args.max_array_gib,
                    seed=args.seed, nodata=nodata, epsg=4326, libraries=LIBRARIES)
    metadata_path.write_text(json.dumps(metadata, indent=2))

    columns = ["machine", "replicate", "group", "algorithm", "pixel_size", "library", "order",
               "seconds", "peak_rss_gib", "baseline_rss_gib", "pre_run_peak_rss_gib",
               "peak_after_open_gib", "peak_after_align_gib", "end_rss_gib", "peak_minus_baseline_gib", "output_bytes", "estimated_array_gib",
               "validation", "all_match", "status", "error", "gdal_version", "rasterio_version", "numpy_version",
               "spacetime_version", "spacetime_path", "signatures"]
    conditions = [(group, algorithm, resolution) for group, seq in sequences.items()
                  for algorithm in args.algorithms for resolution in seq]
    print(f"Planned benchmarks: {len(conditions) * len(LIBRARIES) * args.replicates} (before memory guard)", flush=True)
    rng = random.Random(args.seed)
    # Cycle through all six possible orders per condition, seeded and shuffled.
    # Exactly balanced when replicates is a multiple of six.
    orders = {}
    for condition in conditions:
        orders[condition] = list(permutations(LIBRARIES))
        rng.shuffle(orders[condition])
    with output_path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for r in range(args.replicates):
            rng.shuffle(conditions)
            for group, algorithm, resolution in conditions:
                estimated = estimated_array_bytes(args.bounds, resolution, bytes_per_cell)/GIB
                order = orders[(group, algorithm, resolution)][r % len(orders[(group, algorithm, resolution)])]
                results = []
                for position, library in enumerate(order, 1):
                    row = dict(machine=args.machine, replicate=r+1, group=group, algorithm=algorithm,
                               pixel_size=resolution, library=library, order=position,
                               estimated_array_gib=estimated)
                    print(f"Rep {r+1}/{args.replicates} | {group} | {algorithm} | {resolution:.8g} | {library}", flush=True)
                    if estimated > args.max_array_gib:
                        row.update(status="skipped", error="Estimated arrays exceed memory guard")
                    else:
                        config = dict(library=library, inputs=inputs, bounds=args.bounds,
                                      resolution=resolution, algorithm=algorithm, nodata=nodata,
                                      cache_mib=args.cache_mib)
                        row.update(run_worker(config, args.timeout))
                    results.append(row)
                    print(f"  {row['status']}" + (f": {row['seconds']:.3f} s, {row['peak_rss_gib']:.3f} GiB peak RSS" if row["status"] == "ok" else ": " + row.get("error", "")), flush=True)
                reference = next(row for row in results if row["library"] == "GDAL")
                for row in results:
                    if reference["status"] != "ok" or row["status"] != "ok":
                        row["validation"] = "not_checked"
                    elif row["library"] == "GDAL":
                        row["validation"] = "reference"
                    else:
                        row["validation"] = "match" if compare_signatures(
                            reference["signatures"], row["signatures"]) else "mismatch"
                all_match = all(row["validation"] in ("reference", "match") for row in results)
                for row in results:
                    row["all_match"] = all_match
                    if "signatures" in row:
                        row["signatures"] = json.dumps(row["signatures"], separators=(",", ":"))
                    writer.writerow(row)
                f.flush()
                if not all_match:
                    print("  WARNING: incomplete or mismatched comparison; inspect status and signatures.", flush=True)
    print("Results:", output_path)
    print("Settings:", metadata_path)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--worker":
        config = json.loads(Path(sys.argv[2]).read_text())
        Path(sys.argv[3]).write_text(json.dumps(worker(config)))
    else:
        main()
