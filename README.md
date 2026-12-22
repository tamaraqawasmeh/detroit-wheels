# Detroit Wheels

**An interactive story map and print poster about Detroit's bike network.**

The Motor City is building a bike network. *Detroit Wheels* maps how far that network reaches, where the Joe Louis Greenway stands, and where riders still get hurt, using only City of Detroit open data. It's styled like a transit map.

![Poster preview](poster/preview.png)

## What it shows

| | |
|---|---|
| Dedicated bike routes | **~135 miles** (painted, buffered and protected lanes, shared-use paths, open Greenway), counting overlapping records once |
| Protected lanes | 41 miles |
| Joe Louis Greenway | 13.1 mi open · 4.8 mi under construction · 12.7 mi funded or planned |
| Detroit within ¼ mile of a dedicated route | **~34%** of the city's area; 68 of 205 neighborhoods have none |
| Bicycle-involved crashes, 2020–2024 | **640**, including 19 deaths and 83 serious injuries |
| Crashes more than 100 ft from a dedicated route | **75%** (see "What the crash number does and doesn't say") |

## What's in this repo

- `index.html`, `css/`, `js/`: an interactive scrollytelling map built with Leaflet, in six chapters: network, protection, the Greenway, reach, crashes, and calmer streets.
- `poster/detroit-wheels-poster-36x24.pdf`: a print-ready 36 × 24 in poster. `poster/poster.svg` is the vector source.
- `data/`: processed GeoJSON used by the map. `data/raw/` holds the original downloads.
- `scripts/`: the reproducible pipeline.

## Data sources (City of Detroit Open Data Portal)

- Bike Lanes (bike routes and facilities, with facility type)
- Joe Louis Greenway Route Segments (with phase: open, under construction, funded, unfunded)
- Traffic Crashes 2020–2024, filtered to `is_bicycle_involved`
- Detroit Slow Streets and Safe Streets for Detroit Corridors
- MoGo Stations and Bicycle Repair Stations
- Current City of Detroit Neighborhoods, City of Detroit Boundary, and Detroit Street Centerline

Downloaded December 22, 2026.

Basemap: Esri World Light Gray Canvas.

## Method and limitations

- **Dedicated routes** are painted, buffered and protected bike lanes, shared-use paths, and open Joe Louis Greenway segments. Shared-lane markings and signed routes are drawn but not counted.
- **Total miles** count each stretch once. The city's bike-lane data and its Greenway data often trace the same trail, such as the Dequindre Cut. When two records run in the same direction within 15 m (about 50 ft), the second is skipped. Added up as recorded, the total would be 148.1 miles. Stricter or looser rules (8 m to 30 m) gave about 136 to 130 miles.
- **Miles by type** are as recorded, so they add up to more than the total. A few miles of route run just outside the city limits.
- **Comparison:** the city's website gives 175.76 miles of bike facilities. Everything in its bike-lane data, including shared lanes and signed routes that aren't counted as dedicated here, adds up to about 179 miles.
- **Painted or protected** follows the city's own label. About 1.3 miles labeled "Bike Lane" also list posts, and are counted as painted.
- **Reach** is the share of a 150-meter grid of sample points in each neighborhood that lies within 402 m (¼ mile) of a dedicated route, measured as straight-line distance, so real trips are often longer. A finer 60 m grid gave the same results: 34% and the same 68 neighborhoods.
- **Crash distance** is the straight-line distance from each crash to the nearest dedicated route. All 640 crashes count. Moving the cutoff from 50 ft to 300 ft changes the share from 76% to 72%.
- **Timing:** crashes go back to 2020, but the routes are as of the download date and carry no opening dates. Some routes may be newer than the crashes near them.
- **MoGo and repair stations** are counted only inside Detroit: 60 of 81 stations and 34 of 49 installed repair stands. The map shows all of them.
- The city's **Greenways** layer is not used, because it doesn't distinguish built routes from planned ones.
- Most Slow Streets segments have no status or completion year, so they're shown as one layer rather than a timeline.

## What the crash number does and doesn't say

About 75% of bike crashes happened more than 100 feet from a dedicated route. That does **not** show that bike routes are safer. Only about 5.6% of the city's street miles are that close to a route (leaving out freeways, ramps and turn lanes), yet about 25% of the crashes happened there. More people may ride on those streets, or they may be busier. The data has no count of riders, so it can't settle the question.

## Corrections, December 2026

| | Before | Now | Why |
|---|---|---|---|
| Dedicated miles | 148 | 135 | Overlapping records were counted twice. |
| Crashes in the 75% | 588 | 640 | Crashes on streets that form a neighborhood's edge, such as Woodward and 8 Mile, were left out by mistake. The share stayed at 75%. |
| Neighborhoods with no route nearby | 66 | 68 | Two very small neighborhoods had been skipped. |
| MoGo stations | 81 | 60 | The earlier count included suburban stations. |
| Repair stands | 49 | 34 | The earlier count included stands outside Detroit, some in Windsor. |

The data was also downloaded again, which changed a few route records slightly.

## Rebuild

```bash
python scripts/fetch_data.py      # download fresh data
python scripts/build_data.py      # analyze -> data/*.geojson
python scripts/build_poster.py    # render poster/poster.svg + poster.html
python -m http.server 8000        # then open http://localhost:8000
```

Python 3.9+ only, with no third-party packages. To export the PDF, print `poster/poster.html` from Chrome or Edge with no margins.

See also [The Care Mile](https://github.com/tamaraqawasmeh/detroit-care-mile) and [The Lead Line](https://github.com/tamaraqawasmeh/detroit-lead-line).
