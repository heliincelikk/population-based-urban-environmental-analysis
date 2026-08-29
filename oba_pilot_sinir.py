import requests
import json
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union

relation_id = 6002883

print("Oba Mahallesi OSM relation verisi çekiliyor...")

# OSM relation full endpoint
url = f"https://api.openstreetmap.org/api/0.6/relation/{relation_id}/full.json"

response = requests.get(
    url,
    headers={
        "User-Agent": "UrbanEnvironmentalAnalysis/1.0"
    },
    timeout=90
)

response.raise_for_status()

data = response.json()

# ============================================================
# NODE KOORDİNATLARINI TOPLA
# ============================================================

nodes = {}

for element in data["elements"]:
    if element["type"] == "node":
        nodes[element["id"]] = (
            element["lon"],
            element["lat"]
        )

# ============================================================
# WAY'LARI TOPLA
# ============================================================

ways = {}

for element in data["elements"]:
    if element["type"] == "way":
        coords = []

        for node_id in element.get("nodes", []):
            if node_id in nodes:
                coords.append(nodes[node_id])

        if len(coords) >= 2:
            ways[element["id"]] = coords

# ============================================================
# RELATION'I BUL
# ============================================================

relation = None

for element in data["elements"]:
    if (
        element["type"] == "relation"
        and element["id"] == relation_id
    ):
        relation = element
        break

if relation is None:
    raise ValueError("Relation bulunamadı.")

# ============================================================
# OUTER WAY'LARI AL
# ============================================================

outer_lines = []

for member in relation.get("members", []):

    if (
        member["type"] == "way"
        and member.get("role") == "outer"
        and member["ref"] in ways
    ):
        outer_lines.append(
            LineString(
                ways[member["ref"]]
            )
        )

if not outer_lines:
    raise ValueError("Outer sınır bulunamadı.")

# ============================================================
# WAY'LARI POLİGONA DÖNÜŞTÜR
# ============================================================

merged_lines = unary_union(outer_lines)

polygons = list(
    polygonize(merged_lines)
)

if not polygons:
    raise ValueError(
        "OSM sınır segmentlerinden polygon üretilemedi."
    )

# En büyük polygonu ana Oba sınırı kabul et
polygon = max(
    polygons,
    key=lambda p: p.area
)

coords = list(
    polygon.exterior.coords
)

# ============================================================
# GEOJSON
# ============================================================

geojson = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {
                "name": "Oba Mahallesi",
                "source": "OpenStreetMap",
                "osm_relation": relation_id
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [lon, lat]
                        for lon, lat in coords
                    ]
                ]
            }
        }
    ]
}

output_file = "oba_pilot_sinir.geojson"

with open(
    output_file,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        geojson,
        f,
        ensure_ascii=False,
        indent=2
    )

print("\nTamamlandı.")
print("Dosya:", output_file)
print("Koordinat sayısı:", len(coords))