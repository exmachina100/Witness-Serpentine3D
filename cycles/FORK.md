# cycles/: the Cycles renderer, hosted here

This folder is **serpcycles** (Python bindings for Cycles, Blender's path
tracer), copied from github.com/chisomobanzi/serpcycles at commit `a9c0e2b`
(release 0.2.1). It is Apache-2.0 (`LICENSE`), Copyright 2026 Chisomo Banzi;
Cycles is Copyright the Blender Foundation and its contributors, Apache-2.0.
The other licences are in `licenses/`.

Witness Mini 3D's **Raytraced** mode loads this module. The app downloads
the build from **this** repository's releases, tag `cycles-v<version>`, and
unpacks only the archive whose SHA-256 is pinned in
`serpentine3d/raytrace/download.py`.

Changes in this copy: the release workflow lives at
`.github/workflows/cycles.yml`, adapted to run from `cycles/`, and it tags
releases `cycles-v<version>`. Nothing in the source is changed.

## Making a release

Edit `release.json` and push; `.github/workflows/cycles.yml` runs.

- `"source": "upstream"` fetches the published serpcycles archives of
  `version`, checks each against `sha256`, and publishes them here
  unchanged (minutes).
- `"source": "build"` builds everything here from this folder: GPU kernels
  (CUDA 12.8, OptiX 8.1), a module for each Python 3.10 to 3.14, packaged
  and tested on four Linux systems and two Windows. It ends in a **draft**
  release (hours). Publish the draft, then put its SHA-256 and sizes in
  `serpentine3d/raytrace/download.py` (`BUILDS`).
