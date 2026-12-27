# SOLOMON-T200-EM Parametric 3D CAD Workspace (200 kWe TRL-Grounded Flight Thruster)

**Hardware License:** `CERN-OHL-P v2`  
**Documentation License:** `CC-BY-SA-4.0`

![SOLOMON-T200-EM Direct B-Rep 3D Cutaway Render](../../docs/assets/solomon_t200_em_3d_cutaway.png)

## 1. Exported 3D Assemblies and Interactive Viewer

All 3D mechanical files in `cad/t200/exports/` are generated directly from OpenCASCADE B-Rep solids via [solomon_t200_cadquery.py](solomon_t200_cadquery.py) and verified interference-free across all 39 coaxial/structural zones by [verify_t200_cad.py](verify_t200_cad.py):

| Artifact | Format | Description |
| :--- | :--- | :--- |
| `exports/solomon_t200_em_full.step` | STEP AP214 (B-Rep) | Complete 360-degree multi-part flight assembly (`OD 590 mm`, `L 1525 mm`, `300.0 kg`) |
| `exports/solomon_t200_em_cutaway.step` | STEP AP214 (B-Rep) | 270-degree quarter-cutaway B-Rep assembly exposing all internal RF, HTS, and cryogenic joints |
| `exports/solomon_t200_em_full.stl` | STL Mesh | Watertight full 3D mesh for 3D printing, visualization, and envelope checks |
| `exports/solomon_t200_em_cutaway.stl` | STL Mesh | Watertight 270-degree cutaway mesh for physical demonstration models |
| `viewer_t200_3d.html` | Self-Contained WebGL HTML | Interactive 3D browser cutaway with orbit, touch zoom, and subsystem toggles ([live GitHub Pages viewer](https://dithiothreitol.github.io/solomon-t36-open-propulsion/)) |

## 2. Regenerating CAD, Blueprints, and 3D Renders

```powershell
# 1. Verify envelope clearances and zero interferences
python cad/t200/verify_t200_cad.py

# 2. Export STEP AP214, STL, and interactive WebGL viewer (Python 3.12 + CadQuery via uv)
python -m uv run --python 3.12 --with cadquery cad/t200/solomon_t200_cadquery.py

# 3. Render direct B-Rep 3D cutaway image
python -m uv run --python 3.12 --with cadquery --with pillow cad/t200/render_t200_3d_cutaway.py

# 4. Regenerate 2-sheet ISO mechanical engineering drawings
python cad/t200/generate_t200_blueprints.py
```

Complete structural stress, modal, buckling, flange preload, CoM/MOI, and manufacturing BOM specifications are documented in [SOLOMON_T200_STRUCTURAL_DESIGN_EN.md](../../docs/en/SOLOMON_T200_STRUCTURAL_DESIGN_EN.md) and [SOLOMON_T200_STRUCTURAL_DESIGN_PL.md](../../docs/pl/SOLOMON_T200_STRUCTURAL_DESIGN_PL.md).
