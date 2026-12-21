<p align="center">
  <img src="assets/logo-256.png" width="96" alt="Witness Mini 3D">
</p>

# Witness Mini 3D

A NURBS modeller from Witness Labs: exact curves, surfaces and solids on the
OpenCASCADE kernel, drawing sheets a workshop can build from, and a Copilot
that can drive all of it. One wide view, a stacked tool column, and quiet
light and dark themes. Linux, Windows and macOS.

## Download

Builds appear on this repository's
[releases page](https://github.com/exmachina100/Witness-Serpentine3D/releases)
once they are published.

| Platform | Download | Notes |
|---|---|---|
| **Linux** | [WitnessMini3D-x86_64.AppImage](https://github.com/exmachina100/Witness-Serpentine3D/releases/latest/download/WitnessMini3D-x86_64.AppImage) | Make it executable and run it. |
| **Linux on ARM** | [WitnessMini3D-aarch64.AppImage](https://github.com/exmachina100/Witness-Serpentine3D/releases/latest/download/WitnessMini3D-aarch64.AppImage) | 64-bit ARM. Make it executable and run it. |
| **Windows** | [WitnessMini3D-Setup-x86_64.exe](https://github.com/exmachina100/Witness-Serpentine3D/releases/latest/download/WitnessMini3D-Setup-x86_64.exe) | Unsigned: choose **More info**, then **Run anyway**. |
| **macOS** | [WitnessMini3D-0.17.1-arm64.dmg](https://github.com/exmachina100/Witness-Serpentine3D/releases/latest/download/WitnessMini3D-0.17.1-arm64.dmg) | Apple Silicon. Unsigned: right-click the app and choose **Open**. |

Each build carries the OpenCASCADE kernel and its own Python, and needs a GPU
with OpenGL 3.3. [Code signing policy](docs/code-signing-policy.md)

## Run from source

```bash
git clone https://github.com/exmachina100/Witness-Serpentine3D.git
cd Witness-Serpentine3D
pip install -e ".[dev]"
serp3d
```

Tests: `pytest tests`.

## Licence

MIT. See [LICENSE](LICENSE), which carries the copyright notice of the code
this app is built from.
