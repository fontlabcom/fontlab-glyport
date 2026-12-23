---
this_file: src_docs/md/installation.md
---

# Installation

User-facing examples require `fontlab-fly>=1.3.0` alongside Glyport and its declared dependencies. Fly shares the canonical provider modules; Glyport library code keeps direct imports to avoid a dependency cycle.

## Install

Open `install.vfpy` in FontLab 9 and restart after installation. The stub uses [fontlab-instamix](https://github.com/fontlabcom/fontlab-python-instamix) 1.0.13 or later for extension `com.fontlab.glyport`. If it needs to install Instamix, it uses PyPI only when no local wheel is present. An incompatible local wheel set stops installation.

Host code targets Python 3.11 arm64; metadata permits Python 3.11+ externally. A terminal environment is not visible in FontLab.

For a terminal install, use uv to install Glyport with the reviewed App and Pens wheels in the selected interpreter. Editable installation into FontLab is owner-managed.

Do not change FontLab's live environment without the owner's instruction; choose that interpreter explicitly. Glyport requires `fissix>=24.4.24`, `glyphslib>=6.16.1`, `fontlab-fontlabapp>=1.2.44` and `fontlab-python-pens>=1.0.0`. Use genuine reviewed App and Pens distributions. GlyphData supplies named-glyph categories; imports and data loading stay lazy. A sys.path launcher does not install dependencies. Glyport never installs packages automatically. Optional extras, retained for existing installers:

| Extra       | Purpose                                                                                                      |
| ----------- | ------------------------------------------------------------------------------------------------------------ |
| `cocoa`     | PyObjC Cocoa frameworks on macOS; install in the chosen host environment for the native route.               |
| `geometry`  | Public fontTools for exact bounds; FontLab's bundled private fontTools can also supply supported operations. |
| `boolean`   | skia-pathops for detached-layer overlap removal.                                                             |
| `glyphdata` | Legacy installer name; retains the same glyphsLib minimum as the base package.                               |
| `native`    | External driver for `glyport verify --native`. Supply the workspace’s `fontlab-remopy>=0.2` wheel.     |
| `test`      | pytest and fontTools for source tests.                                                                       |

See [DEPENDENCIES.md](https://github.com/fontlabcom/fontlab-glyport/blob/main/DEPENDENCIES.md) for environment boundaries. Remopy runs externally.
