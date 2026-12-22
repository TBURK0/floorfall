Original mesh geometry. Material derivatives copied unmodified from mat_mossy_concrete_wall, mat_wet_cracked_asphalt, mat_corroded_steel_plate; provenance inherited below.

### mat_mossy_concrete_wall
# Source: Mossy Concrete Wall
Photo-based Concrete Moss by Rob Tuytel, Poly Haven: https://polyhaven.com/a/concrete_moss
License: Creative Commons CC0 1.0 Universal, https://polyhaven.com/en/license ; https://creativecommons.org/publicdomain/zero/1.0/
Exact input files:
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/concrete_moss/concrete_moss_diff_2k.png
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/concrete_moss/concrete_moss_nor_gl_2k.png
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/concrete_moss/concrete_moss_rough_2k.png

Application: seamless 3 m square repeat, authored for upright damp concrete. Albedo gently desaturated and cooled, retaining physical runoff and green moss contrast; roughness remapped mildly (not converted to gloss); positive-Y tangent normal preserved exactly from source. Albedo is sRGB; normal and roughness are linear data. Previews rendered in Blender 5.2 Cycles on actual maps with a grazing key and independently framed standard/close views. No engine import or final device shading implied.

Revision: the first native render read too yellow-green. The final calibration reduced chroma and yellow key tint, and an extra shifted two-repeat preview makes the albedo/normal border test visible. Provider input MD5 (diffuse, normal, roughness): 67f1fbd8d729ac109c2fd3916cc28cad, 1f26ffeadf4dc242d725f8833dc108bc, 872addb54b92a8e24f67152c74fa0774.

### mat_wet_cracked_asphalt
# Source: Wet Cracked Asphalt
Photo-based Asphalt 02 by Rob Tuytel, Poly Haven: https://polyhaven.com/a/asphalt_02
License: CC0 1.0 Universal, https://polyhaven.com/en/license ; https://creativecommons.org/publicdomain/zero/1.0/
Exact source files:
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/asphalt_02/asphalt_02_diff_2k.png
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/asphalt_02/asphalt_02_nor_gl_2k.png
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/asphalt_02/asphalt_02_rough_2k.png

3 m physical repeat. Real fissures and aggregate preserved from photo-based records; periodic dampness mixes measured donor roughness with darker runoffs and cooler dark points. Low troughs have roughness down to .15; high aggregate remains rough. No smooth discs, emissive paint, or standing-water simulation. sRGB albedo; linear roughness and unchanged positive-Y tangent normals. Previews use actual Cycles material under an oblique area light; no engine fidelity claim.

### mat_corroded_steel_plate
# Source: Corroded Steel Plate
Rusty Metal Sheet by Amal Kumar, Poly Haven: https://polyhaven.com/a/rusty_metal_sheet
License: CC0 1.0 Universal, https://polyhaven.com/en/license ; https://creativecommons.org/publicdomain/zero/1.0/
Exact inputs:
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/rusty_metal_sheet/rusty_metal_sheet_diff_2k.png
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/rusty_metal_sheet/rusty_metal_sheet_nor_gl_2k.png
- https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/rusty_metal_sheet/rusty_metal_sheet_rough_2k.png

2 m physical repeat; flat steel receiver, not corrugated cladding. Native source pitting and varied oxide patches kept; brown rust localized and cooled; author roughness separates oxidized and surviving plate. Artist-derived metalness mask estimates oxide exclusion from color, not measured; treat as data. Albedo sRGB, normal positive-Y tangent and roughness linear. Staged mapA/N/R/M candidates are previewed in Blender. No Studio import verified.
