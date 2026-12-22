"""Download the raw inputs for Detroit Wheels from the City of Detroit Open Data Portal into data/raw/."""
import json
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
B = "https://services2.arcgis.com/qvkbeam7Wirps6zC/arcgis/rest/services"
NOT_RIDEABLE = ("RAMP", "Fwy", "TURN")  # street types left out of the street comparison
CRASH_LAYERS = {2020: 9, 2021: 10, 2022: 11, 2023: 12, 2024: 13}


def get(url, **params):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=120) as r:
        return json.load(r)


def features(service, layer=0, fields="*", where="1=1", simplify=0):
    feats, offset = [], 0
    while True:
        params = dict(where=where, outFields=fields, outSR=4326, f="geojson", resultOffset=offset, resultRecordCount=1000)
        if simplify:
            params["maxAllowableOffset"] = simplify
        d = get(f"{B}/{service}/FeatureServer/{layer}/query", **params)
        batch = d["features"]
        feats += batch
        if not batch or not d.get("properties", {}).get("exceededTransferLimit"):
            return feats
        offset += len(batch)


def save(name, feats):
    (RAW / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    print(name, len(feats))


def save_streets():
    """Street centerlines, geometry only and rounded to about 1 m, to keep the file small."""
    where = "STREETTYPE NOT IN ({}) OR STREETTYPE IS NULL".format(",".join(f"'{t}'" for t in NOT_RIDEABLE))
    url = f"{B}/Detroit_Street_Centerline/FeatureServer/0/query"
    total = get(url, where=where, returnCountOnly="true", f="json")["count"]
    page = lambda o: get(url, where=where, outFields="OBJECTID_1", outSR=4326, f="geojson", orderByFields="OBJECTID_1", resultOffset=o, resultRecordCount=1000)["features"]
    with ThreadPoolExecutor(4) as pool:
        feats = [f for batch in pool.map(page, range(0, total, 1000)) for f in batch]
    assert len(feats) == total, f"expected {total} streets, got {len(feats)}"
    geoms = [f["geometry"] for f in feats if f["geometry"]]
    lines = [l for g in geoms for l in ([g["coordinates"]] if g["type"] == "LineString" else g["coordinates"])]
    rounded = [[[round(x, 5), round(y, 5)] for x, y, *_ in l] for l in lines]
    feature = {"type": "Feature", "properties": {}, "geometry": {"type": "MultiLineString", "coordinates": rounded}}
    (RAW / "streets.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [feature]}, separators=(",", ":")))
    print("streets", len(lines))


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    save("bike_lanes", features("bike_routes_and_facilities", fields="route_name,on_road_type,protected_bike_lane_type,trail_type,jurisdiction"))
    save("greenways", features("gsd_city_of_detroit_greenways", fields="greenway_name,tier,typology"))
    save("jlg", features("Joe_Louis_Greenway_Routes", fields="ROUTE_SEGMENT_NAME,PHASE,PHASE_DESCRIPTION,TYPOLOGY"))
    save("mogo", features("mogo_stations", fields="station_name,capacity"))
    save("repair", features("Bicycle_Repair_Stations", fields="STATION_NAME,STATUS,NEIGHBORHOOD"))
    save("slow_streets", features("detroit_slow_streets", fields="street_name,neighborhood,completion_year,status", simplify=0.00005))
    save("safe_streets", features("safe_streets_for_detroit_corridors", fields="street_name,corridor_extents,scope_type,status,completion_year"))
    save("neighborhoods", features("Current_City_of_Detroit_Neighborhoods", fields="nhood_name,council_district"))
    save("boundary", features("City_of_Detroit_Boundary", fields="name"))
    save_streets()
    # One layer per year, downloaded side by side.
    year = lambda layer: features("Traffic_Crashes", layer, "crash_id,crash_date,year,primary_road,intersecting_road,num_fatal_injuries,num_suspected_serious_injuries,most_severe_injury_code",
                                  where="is_bicycle_involved='true'")
    with ThreadPoolExecutor(5) as pool:
        save("bike_crashes", [f for batch in pool.map(year, CRASH_LAYERS.values()) for f in batch])


if __name__ == "__main__":
    main()
