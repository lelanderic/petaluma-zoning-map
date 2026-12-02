# Pipeline (reference only)

These are the working scripts that prepared `src/assets/` from the City's files for the second-reading map. They were run step by step with hand checks in between, so they are a record of the method and not a one-command rebuild. Paths inside them point at a scratch folder.

| Script | What it did |
|---|---|
| `00_strip_text.py` | Removed the PDF text layer (legend and title) from Exhibit C before rendering at 300 dpi. Street labels are part of the map image and stay. |
| `01_classify_pixels.py` | Matched each pixel of Sheet 2 (zones without parcel lines) to a legend color. |
| `02_fit_georeference.py`, `georef.json` | Fitted the City's city-limit polygon to the boundary drawn on the map: about 13.86 feet per pixel, north up (California State Plane Zone II, feet). |
| `03_zone_by_parcel.py` | Drew the City's parcels onto the map grid and gave each parcel its majority zone color. Parcels showing more than one color keep the pixel-level reading. Compares the result with General Plan designations. |
| `04_fill_hidden_and_compare_readings.py` | Filled parcels hidden under street-name labels from the first-reading map or their neighbors, and listed parcels whose zone differs between the November 9 and December 7 maps. |
| `05_trace_overlays.py` | Traced overlay areas from Sheet 3 by symbol color and found the historic landmark stars. |
| `06_build_assets.py` | Wrote the lookup grids (zones, overlays, General Plan land use, PUD/PCD ids) and the cleaned base image from Sheet 2.A. |
| `07_build_search_index.py` | Built `public/parcels.json` from the City's parcel and address layers: each parcel's majority zone, land use, overlays, outline and a flag where the reading is weak. |
| `streets.txt` | Key vertices of major streets from the City's street layer, used for the street labels in the simple-groups view. |

Inputs not stored in this repository: the City PDFs (Exhibit C of December 7, 2026; Exhibits B and C of November 9, 2026; Exhibit E) and the GIS download (`petaluma_gis.json`, about 3.8 MB, from `maps.cityofpetaluma.net` on November 10, 2026).

Python packages used: numpy, scipy, Pillow, opencv-python, pikepdf. `pdftoppm` and `pdftotext` (poppler) rendered and read the PDFs.
