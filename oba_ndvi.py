import json
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import shape, mapping
from shapely.ops import transform
from pyproj import Transformer

# =========================
# DOSYA YOLLARI
# =========================
geojson_path = "oba_pilot_sinir.geojson"
b04_path = r"obasentinal\2026-06-29-00_00_2026-06-29-23_59_Sentinel-2_L2A_B04_(Raw).tiff"
b08_path = r"obasentinal\2026-06-29-00_00_2026-06-29-23_59_Sentinel-2_L2A_B08_(Raw).tiff"
output_path = "oba_ndvi_2026_06_29.tif"

# =========================
# OBA SINIRINI YÜKLE
# =========================
with open(geojson_path, "r", encoding="utf-8") as f:
    geojson_data = json.load(f)

if geojson_data["type"] == "FeatureCollection":
    geom = shape(geojson_data["features"][0]["geometry"])
elif geojson_data["type"] == "Feature":
    geom = shape(geojson_data["geometry"])
else:
    geom = shape(geojson_data)

# =========================
# RASTERLARI AÇ
# =========================
with rasterio.open(b04_path) as src_b04, rasterio.open(b08_path) as src_b08:
    print("\n=========================")
    print("RASTER BİLGİSİ")
    print("=========================")
    print("B04 CRS:", src_b04.crs)
    print("B08 CRS:", src_b08.crs)
    print("B04 bounds:", src_b04.bounds)
    print("B08 bounds:", src_b08.bounds)

    # Gerekirse geometriyi raster CRS'ine çevir
    raster_crs = src_b04.crs
    if raster_crs is not None and raster_crs.to_string() != "EPSG:4326":
        transformer = Transformer.from_crs("EPSG:4326", raster_crs, always_xy=True)
        geom_projected = transform(transformer.transform, geom)
    else:
        geom_projected = geom

    geometry = [mapping(geom_projected)]

    # Sınırla kırp
    b04_clip, out_transform = mask(src_b04, geometry, crop=True, nodata=np.nan)
    b08_clip, _ = mask(src_b08, geometry, crop=True, nodata=np.nan)

    # Tek bandı al
    b04 = b04_clip[0].astype("float32")
    b08 = b08_clip[0].astype("float32")

    # Sentinel L2A raw değerleri scale edilmiş olabilir, ama NDVI oran olduğu için
    # aynı ölçekle bölündüğünden direkt kullanılabilir.
    denominator = b08 + b04

    with np.errstate(divide="ignore", invalid="ignore"):
        ndvi = (b08 - b04) / denominator

    # Geçersiz değerleri NaN yap
    ndvi[~np.isfinite(ndvi)] = np.nan
    ndvi[(ndvi < -1) | (ndvi > 1)] = np.nan

    # Geçerli pikseller
    valid = ndvi[np.isfinite(ndvi)]

    print("\n=========================")
    print("OBA NDVI SONUÇLARI")
    print("=========================")
    print(f"Geçerli piksel sayısı: {valid.size}")

    if valid.size > 0:
        print(f"Ortalama NDVI: {valid.mean():.4f}")
        print(f"Medyan NDVI: {np.median(valid):.4f}")
        print(f"Minimum NDVI: {valid.min():.4f}")
        print(f"Maksimum NDVI: {valid.max():.4f}")

        print("\nVejetasyon oranları:")
        print(f"NDVI > 0.20 oranı: {(valid > 0.20).mean() * 100:.2f} %")
        print(f"NDVI > 0.30 oranı: {(valid > 0.30).mean() * 100:.2f} %")
        print(f"NDVI > 0.50 oranı: {(valid > 0.50).mean() * 100:.2f} %")
    else:
        print("Geçerli NDVI pikseli bulunamadı!")

    # Çıktı rasterı kaydet
    out_meta = src_b04.meta.copy()
    out_meta.update({
        "driver": "GTiff",
        "height": ndvi.shape[0],
        "width": ndvi.shape[1],
        "transform": out_transform,
        "count": 1,
        "dtype": "float32",
        "nodata": np.nan
    })

    with rasterio.open(output_path, "w", **out_meta) as dst:
        dst.write(ndvi.astype("float32"), 1)

print(f"\nNDVI raster kaydedildi: {output_path}")