import json
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.warp import transform_geom

# ============================================================
# DOSYALAR
# ============================================================

st_file = "LC08_L2SP_177035_20260627_20260707_02_T1_ST_B10.TIF"
sinir_file = "mahmutlar_pilot_sinir.geojson"

# ============================================================
# MAHMUTLAR SINIRINI OKU
# GeoJSON varsayılan olarak EPSG:4326 kabul edilir
# ============================================================

with open(sinir_file, "r", encoding="utf-8") as f:
    geojson = json.load(f)

if geojson["type"] == "FeatureCollection":
    geometry = geojson["features"][0]["geometry"]
elif geojson["type"] == "Feature":
    geometry = geojson["geometry"]
else:
    geometry = geojson

# ============================================================
# LANDSAT RASTERINI AÇ
# ============================================================

with rasterio.open(st_file) as src:

    print("\n==============================")
    print("RASTER BİLGİSİ")
    print("==============================")
    print("Landsat CRS:", src.crs)
    print("Raster bounds:", src.bounds)

    # --------------------------------------------------------
    # GeoJSON sınırını Landsat CRS'ine dönüştür
    # --------------------------------------------------------

    geometry_reprojected = transform_geom(
        "EPSG:4326",
        src.crs,
        geometry,
        precision=6
    )

    # --------------------------------------------------------
    # Mahmutlar sınırına kırp
    # --------------------------------------------------------

    clipped, transform = mask(
        src,
        [geometry_reprojected],
        crop=True
    )

    profile = src.profile.copy()

    raw = clipped[0].astype("float32")

    if src.nodata is not None:
        raw[raw == src.nodata] = np.nan

# ============================================================
# LANDSAT COLLECTION 2 LEVEL-2
# SURFACE TEMPERATURE DÖNÜŞÜMÜ
#
# Kelvin:
# ST = DN * 0.00341802 + 149.0
#
# Celsius:
# °C = Kelvin - 273.15
# ============================================================

temperature_kelvin = raw * 0.00341802 + 149.0

temperature_celsius = (
    temperature_kelvin - 273.15
)

# ============================================================
# GEÇERSİZ / FİZİKSEL OLMAYAN DEĞERLER
# ============================================================

temperature_celsius[
    (temperature_celsius < -50) |
    (temperature_celsius > 80)
] = np.nan

valid = temperature_celsius[
    np.isfinite(temperature_celsius)
]

# ============================================================
# SONUÇLAR
# ============================================================

print("\n==============================")
print("MAHMUTLAR LST SONUÇLARI")
print("==============================")

if valid.size == 0:

    print("Geçerli sıcaklık pikseli bulunamadı.")

else:

    print(
        "Geçerli piksel sayısı:",
        valid.size
    )

    print(
        "Ortalama yüzey sıcaklığı:",
        round(float(np.nanmean(valid)), 2),
        "°C"
    )

    print(
        "Medyan yüzey sıcaklığı:",
        round(float(np.nanmedian(valid)), 2),
        "°C"
    )

    print(
        "Minimum:",
        round(float(np.nanmin(valid)), 2),
        "°C"
    )

    print(
        "Maksimum:",
        round(float(np.nanmax(valid)), 2),
        "°C"
    )

    print(
        "75. yüzdelik:",
        round(
            float(np.nanpercentile(valid, 75)),
            2
        ),
        "°C"
    )

    print(
        "90. yüzdelik:",
        round(
            float(np.nanpercentile(valid, 90)),
            2
        ),
        "°C"
    )

# ============================================================
# RASTER KAYDET
# ============================================================

profile.update({
    "driver": "GTiff",
    "height": temperature_celsius.shape[0],
    "width": temperature_celsius.shape[1],
    "transform": transform,
    "count": 1,
    "dtype": "float32",
    "nodata": -9999.0
})

output = np.where(
    np.isfinite(temperature_celsius),
    temperature_celsius,
    -9999.0
).astype("float32")

output_file = "mahmutlar_lst_2026_06_27.tif"

with rasterio.open(
    output_file,
    "w",
    **profile
) as dst:

    dst.write(output, 1)

print("\nKaydedildi:")
print(output_file)