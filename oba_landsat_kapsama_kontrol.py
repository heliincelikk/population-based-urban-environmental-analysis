import json
import rasterio
from rasterio.warp import transform_geom
from shapely.geometry import shape, box

sinir_file = "oba_pilot_sinir.geojson"
lst_file = "LC08_L2SP_177035_20260627_20260707_02_T1_ST_B10.TIF"

# Oba sınırı
with open(sinir_file, "r", encoding="utf-8") as f:
    data = json.load(f)

if data["type"] == "FeatureCollection":
    geom = data["features"][0]["geometry"]
elif data["type"] == "Feature":
    geom = data["geometry"]
else:
    geom = data

with rasterio.open(lst_file) as src:

    print("\n==============================")
    print("LANDSAT KAPSAMA KONTROLÜ")
    print("==============================")

    print("Landsat CRS:", src.crs)
    print("Landsat bounds:", src.bounds)

    # Oba sınırını Landsat CRS'ine dönüştür
    geom_projected = transform_geom(
        "EPSG:4326",
        src.crs,
        geom
    )

    oba_shape = shape(geom_projected)

    raster_shape = box(
        src.bounds.left,
        src.bounds.bottom,
        src.bounds.right,
        src.bounds.top
    )

    intersection = oba_shape.intersection(raster_shape)

    coverage = (
        intersection.area / oba_shape.area * 100
        if oba_shape.area > 0
        else 0
    )

    print(
        "\nOba Landsat ST_B10 kapsama oranı:",
        round(coverage, 2),
        "%"
    )

print("\n==============================")
print("KAPSAMA KONTROLÜ TAMAMLANDI")
print("==============================")