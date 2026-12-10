# Spacetime: Computational Benchmarks and Reproducibility

This repository contains the source code, computational benchmarks, case study analyses, and figure-generation scripts associated with the Spacetime manuscript. These analyses evaluate the computational performance and programming complexity of Spacetime relative to existing geospatial processing libraries.

## Computational benchmarks

The benchmarks compare Spacetime, GDAL, and Rasterio across a series of spatiotemporal data-processing tasks, including a climate delta-method case study and parameter sweeps evaluating computational performance under different processing conditions.

Benchmarking is conducted on two independent computing systems:

- Apple Mac Studio
- Apple MacBook Pro

Each benchmark is replicated 30 times per machine.

## Computational environment

The hardware specifications, operating system versions, Python environments, package versions, and underlying geospatial library versions are documented separately for each machine in the `reproducibility/` directory.

Each machine-specific directory contains the following files:

| File | Description |
|---|---|
| `environment.yml` | Conda environment and package dependencies |
| `requirements.txt` | Python package inventory |
| `packages.txt` | Installed packages and distribution channels |
| `hardware.txt` | Hardware and operating system specifications |
| `library_versions.txt` | Versions of primary packages and underlying compiled libraries |

### Recreating the computational environment

The Conda environment used on the Mac Studio can be recreated using:

```bash
conda env create -n spacetime_benchmark -f reproducibility/mac_studio/environment.yml
conda activate spacetime_benchmark
```

Alternatively, the MacBook Pro environment is documented in `reproducibility/macbook_pro/`.

Exact Conda package builds are provided for platform-specific reproducibility. Package availability may differ across operating systems and processor architectures.

## Delta-method case study

The delta-method case study compares the implementation of a climate projection workflow using Spacetime, GDAL, and Rasterio.

All three implementations use equivalent input datasets, spatial and temporal processing parameters, and mathematical operations to generate daily future temperature estimates.

The GDAL and Rasterio implementations are streamlined to retain intermediate arrays in memory, whereas Spacetime follows its native cube-based workflow. Final outputs are compared numerically to assess equivalence.

Execution times are recorded for three processing stages:

1. Input preparation and spatial alignment.
2. Monthly delta calculation.
3. Final daily estimate calculation and output writing.

Total execution time is calculated as the sum of these stages. Library execution order is randomized within each replicate to reduce systematic caching effects.

## Input data

The case study uses historical daily maximum temperature data from Daymet and projected monthly maximum temperature data from CHELSA.

Input data must be obtained separately from the original data providers. Dataset versions, acquisition instructions, and preprocessing requirements should be consulted before executing the benchmark scripts.

## Reproducing manuscript figures

Benchmark results are retained as CSV files to allow manuscript figures to be reproduced independently of the computational benchmarks.

Figure-generation scripts are written in R using ggplot2. Raw benchmark results are retained for each computing system to facilitate independent evaluation of computational performance.

## Spacetime software

The Spacetime libraries are available for Python (`spacetimepy`) and R (`spacetimer`).