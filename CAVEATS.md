# Caveats

Read this before relying on the map or sharing it.

## Status

- **Unofficial.** This is not a City of Petaluma product. It is a reading aid built from public City documents.
- **Proposed zoning.** It shows the citywide zoning map presented for second reading (Exhibit C, December 7, 2026). The zoning had not been adopted when this was built and may still change.
- **Not for property decisions.** For anything that matters about a specific property, confirm with the City of Petaluma Planning Division.

## What changed since first reading

Found by comparing the November 9 and December 7 versions of Exhibit C, and from the City's summary of changes (Exhibit E, revised December 7, 2026).

- **Floodway label.** Floodway inside the Central Petaluma Specific Plan area is now mapped as P-FW. The first-reading map used a separate CS-FW label. The City's summary confirms this.
- **About 10 acres near Old Redwood Highway.** Three parcels at the north end of the city, in the area the City's current zoning layer calls Redwood Business Park / Sequoia Terrace, changed from PCD to CI-BP. Their General Plan designation is Business Park. This change is visible on the maps but is not listed in the City's summary. The map's "Changed since first reading" overlay shows it.
- **3100 Lakeville Highway.** The City's summary says this property stays in the Lakeville Business Park PCD after the owner withdrew a rezoning request. It appears as PCD on both versions of the map.
- **Historic landmarks.** The overlay sheet now marks landmarks with stars.
- **Ordinance text.** Between the two versions of Exhibit B, four things changed in substance. Table 4.5 gained a note that front and rear setbacks in R-RLD, R-RDIV and R-RMD must total at least 20 feet. Chapter 29 added mini-storage to the uses prohibited in the Maker/Microbusiness zone. The inclusionary housing threshold in §3.040 rose from 11 units to 21. The glossary now says Farm Animal Keeping does not include seasonal or temporary grazing. The first two are reflected on the map; the last two concern things the map does not show.
- **No other differences were found** between the two maps on parcels whose color is clearly visible in both. Parcels hidden under street-name labels on the new map could not be compared.

## How zones are determined

- **Zones are read from the colors of the City's map image.** The City had not published the proposed zoning as GIS data when this was built.
- **Parcel by parcel.** Each parcel, using parcel shapes from the City's public GIS, takes the zone color that covers most of it on the map. This is more reliable than the first version of this map, which read every pixel separately.
- **Parcels under labels.** About 1,100 parcels sit under street-name labels printed on the City's map, so their color cannot be seen. About 720 of them have the same zone on the first-reading map and on their visible neighbors. For the rest, the zone comes from the first-reading map (about 250), from neighbors only (about 110), or from neighbors where the two disagreed (about 35). A zone change at second reading on one of these parcels would not be detected.
- **Parcels with more than one color.** About 850 parcels show more than one zone color. Inside those, and along streets and waterways, the zone is read pixel by pixel and can be off by a few map pixels. One pixel is about 14 feet.
- **Check against the General Plan.** Where a zone implements a single General Plan designation, the zone read from the map matches the parcel's designation in the City's GIS for about 98.5% of parcels. The remaining 150 or so may be real differences between the two City datasets or reading errors. They have not been reviewed one by one.
- **Streets are not zoned on this map.** Pointing at a street shows the nearest zone within about 60 feet.
- **Planned districts.** PUD and PCD areas have their own adopted standards, which this map does not include.

## Address and parcel number search

- **What it covers.** About 20,600 parcels inside the city, from the City's public parcel layer, downloaded December 1, 2026. About 97% have a street address; the rest can be found by parcel number or by clicking the map. Unit numbers are dropped, so every unit at an address leads to the same parcel.
- **What it shows.** The zone that covers most of the parcel, the General Plan land use, any PUD or PCD name and any overlay that covers at least 15% of the parcel.
- **Flagged parcels.** About 1,500 parcels are flagged "zone inferred" because they are hidden under a street-name label on the City's map or are too small to read. About 950 are flagged "more than one zone". These counts are higher than the ones above because the search uses the assessor's parcels, which are more finely divided, and a stricter test.
- **Parcels with no zone color.** About 100 parcels are left uncolored on the City's map and are reported as "No zone shown". Most are private streets, creek corridors and rights-of-way. One is a 1.5-acre detached piece of the city near Adobe Road (parcel 136-060-030), which an earlier version of this map wrongly showed as Industrial. The list is in `pipeline/uncolored_parcels.json`.
- **What it leaves out.** Only the address, parcel number and parcel outline are taken from the City's data. Owner names, assessed values and sale prices are not included.
- **Not a determination.** A search result is this map's reading of the City's map for that parcel. It is not a zoning verification.

## Zone descriptions and standards

- **Checked against the second-reading text.** Descriptions and numbers come from Exhibit B (Amendments in Clean). They were first transcribed from the November 9, 2026 version and then compared with the December 7, 2026 version. The zone table, the zone purposes, the standards tables for density, height, floor area and lot size, the overlay chapter, the flood chapter and SmartCode Section 2 are word-for-word the same in both, apart from the setback note below.
- **Paraphrased and simplified.** The one-line descriptions paraphrase the purpose statements. Table footnotes, exceptions, step-down details and bonus provisions are mostly left out. Allowed uses are not listed.
- **Central Petaluma Specific Plan zones** (T4, T5, T6, D1 to D4, CS) are regulated by the SmartCode. The map points to the relevant SmartCode table or section and does not summarize those standards.
- **"Formerly" zone names** come from Exhibit B Table 2-2. Where one former zone splits into several new ones, the map says "(part)".

## Overlays

- **Traced from the image.** Flood plain, historic district, senior mobile home park, fairgrounds and T6-Open areas are traced from the overlay sheet (Sheet 3). Boundaries are approximate.
- **Flood plain.** The 100-year and 500-year areas are filled in from hatch patterns on the map, which blurs their edges. Use FEMA's maps for flood questions.
- **Senior mobile home parks.** Four areas were traced. The ordinance (§5.060) lists five parks. Two adjacent parks may have merged in the tracing, or one may be missing.
- **Historic landmarks.** Seventeen stars were found on the overlay sheet. A few more may be hidden under labels or other symbols. The map does not name the landmarks.
- **Historic districts.** Very small districts may not have been picked up.

## Data from the City's public GIS

Downloaded November 10, 2026 from `maps.cityofpetaluma.net`. These layers can change after that date.

- **Parcel shapes and General Plan land use** come from the adopted General Plan 2050 parcel layer.
- **PUD and PCD names** come from the City's current zoning layer, which reflects the 2008 ordinance. They cover about 95% of the proposed PUD and PCD land. Names are missing on the rest and may be out of date where districts have changed.
- **Street labels.** The detailed view shows the labels printed on the City's map. The simple-groups view covers those and shows labels placed from the City's street centerline layer, so positions there are approximate. The scale bar is fitted to the map and is approximate.

## Things in the source documents worth knowing

- **Zones not on the map legend.** The ordinance establishes R-RR (Rural Residential) and MU-TC (Town Center Mixed Use), which do not appear in the Exhibit C legend. This map therefore has no areas with those zones.

## Choices made by this map

- **"7 simple groups"** is this map's own grouping for readability. It is not a classification in the ordinance. In particular, the SmartCode T zones are grouped with mixed use and the D zones with commercial and industrial.
- **"Share of map"** figures are estimates from pixel counts and leave out streets.

## How it was made

The map was built with Claude, an AI model, from the City's exhibits and public GIS layers. Zone facts were transcribed from the exhibits and spot-checked, but they have not been reviewed by City staff or a planner.
