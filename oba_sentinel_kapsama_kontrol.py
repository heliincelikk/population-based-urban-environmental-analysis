import json
import rasterio
from rasterio.warp import transform_geom
from shapely.geometry import shape, box

# ============================================================
# DOSYALAR
# ============================================================

oba_sinir = "oba_pilot_sinir.geojson"

b04_file = r"obasentinal\2026-06-29-00_00_2026-06-29-23_59_Sentinel-2_L2A_B04_(Raw).tiff"
b08_file = r"obasentinal\2026-06-29-00_00_2026-06-29-23_59_Sentinel-2_L2A_B08_(Raw).tiff"

# ============================================================
# OBA SINIRINI OKU
# ============================================================

with open(oba_sinir, "r", encoding="utf-8") as f:
    data = json.load(f)

if data["type"] == "FeatureCollection":
    geom = data["features"][0]["geometry"]
elif data["type"] == "Feature":
    geom = data["geometry"]
else:
    geom = data

# ============================================================
# B04 KAPSAMA KONTROLÜ
# ============================================================

with rasterio.open(b04_file) as src:

    print("\nB04 CRS:", src.crs)
    print("B04 bounds:", src.bounds)

    oba_geom_raster_crs = transform_geom(
        "EPSG:4326",
        src.crs,
        geom
    )

    oba_shape = shape(oba_geom_raster_crs)

    raster_box = box(
        src.bounds.left,
        src.bounds.bottom,
        src.bounds.right,
        src.bounds.top
    )

    intersection = oba_shape.intersection(raster_box)

    oba_area = oba_shape.area
    intersection_area = intersection.area

    coverage = (
        intersection_area / oba_area * 100
        if oba_area > 0
        else 0
    )

    print(
        "\nB04 Oba kapsama oranı:",
        round(coverage, 2),
        "%"
    )

# ============================================================
# B08 KAPSAMA KONTROLÜ
# ============================================================

with rasterio.open(b08_file) as src:

    oba_geom_raster_crs = transform_geom(
        "EPSG:4326",
        src.crs,
        geom
    )

    oba_shape = shape(oba_geom_raster_crs)

    raster_box = box(
        src.bounds.left,
        src.bounds.bottom,
        src.bounds.right,
        src.bounds.top
    )

    intersection = oba_shape.intersection(raster_box)

    oba_area = oba_shape.area
    intersection_area = intersection.area

    coverage = (
        intersection_area / oba_area * 100
        if oba_area > 0
        else 0
    )

    print(
        "B08 Oba kapsama oranı:",
        round(coverage, 2),
        "%"
    )

# ============================================================
# SONUÇ
# ============================================================

print("\n==============================")
print("KAPSAMA KONTROLÜ TAMAMLANDI")
print("==============================")