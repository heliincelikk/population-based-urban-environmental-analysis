import json
import numpy as np
import rasterio
from rasterio.mask import mask

# ============================================================
# 1) Mahmutlar pilot sınırını yükle
# ============================================================
with open("mahmutlar_pilot_sinir.geojson", "r", encoding="utf-8") as f:
    sinir = json.load(f)

if sinir["type"] == "FeatureCollection":
    geometri = [sinir["features"][0]["geometry"]]
elif sinir["type"] == "Feature":
    geometri = [sinir["geometry"]]
else:
    geometri = [sinir]

# ============================================================
# 2) Sentinel-2 bant dosyaları
# ============================================================
b04_dosya = r"Browser_images\2026-06-29-00_00_2026-06-29-23_59_Sentinel-2_L2A_B04_(Raw).tiff"
b08_dosya = r"Browser_images\2026-06-29-00_00_2026-06-29-23_59_Sentinel-2_L2A_B08_(Raw).tiff"

# ============================================================
# 3) B04 ve B08'i Mahmutlar sınırına göre kırp
# ============================================================
with rasterio.open(b04_dosya) as src_red:
    red, transform = mask(src_red, geometri, crop=True, nodata=0)
    red_meta = src_red.meta.copy()

with rasterio.open(b08_dosya) as src_nir:
    nir, _ = mask(src_nir, geometri, crop=True, nodata=0)

# Tek band olduğu için ilk katmanı al
red = red[0].astype("float32")
nir = nir[0].astype("float32")

# ============================================================
# 4) Geçersiz değerleri temizle
# ============================================================
# Her iki bantta da 0 olanları geçersiz kabul edelim
gecersiz_maske = (red == 0) | (nir == 0)

red[gecersiz_maske] = np.nan
nir[gecersiz_maske] = np.nan

# ============================================================
# 5) NDVI hesapla
# NDVI = (NIR - RED) / (NIR + RED)
# ============================================================
with np.errstate(divide="ignore", invalid="ignore"):
    ndvi = (nir - red) / (nir + red)

# NDVI teorik olarak -1 ile +1 arasında olur
ndvi[(ndvi < -1) | (ndvi > 1)] = np.nan

# ============================================================
# 6) Sonuç istatistikleri
# ============================================================
gecerli_ndvi = ndvi[~np.isnan(ndvi)]

print("\n=========================")
print("NDVI SONUÇLARI")
print("=========================")

if gecerli_ndvi.size == 0:
    print("Geçerli NDVI pikseli bulunamadı.")
else:
    print("Geçerli piksel sayısı:", gecerli_ndvi.size)
    print("Ortalama NDVI:", round(float(np.nanmean(ndvi)), 4))
    print("Medyan NDVI:", round(float(np.nanmedian(ndvi)), 4))
    print("Minimum NDVI:", round(float(np.nanmin(ndvi)), 4))
    print("Maksimum NDVI:", round(float(np.nanmax(ndvi)), 4))

    # Basit eşiklerle yorum
    bitki_02 = np.sum(ndvi > 0.20)
    bitki_03 = np.sum(ndvi > 0.30)
    bitki_05 = np.sum(ndvi > 0.50)
    toplam_gecerli = gecerli_ndvi.size

    print("\nVejetasyon oranları:")
    print("NDVI > 0.20 oranı:", round(bitki_02 / toplam_gecerli * 100, 2), "%")
    print("NDVI > 0.30 oranı:", round(bitki_03 / toplam_gecerli * 100, 2), "%")
    print("NDVI > 0.50 oranı:", round(bitki_05 / toplam_gecerli * 100, 2), "%")

# ============================================================
# 7) NDVI rasterını kaydet
# ============================================================
cikti_meta = red_meta.copy()
cikti_meta.update({
    "driver": "GTiff",
    "height": ndvi.shape[0],
    "width": ndvi.shape[1],
    "transform": transform,
    "count": 1,
    "dtype": "float32",
    "nodata": -9999.0
})

ndvi_kayit = np.where(np.isnan(ndvi), -9999.0, ndvi).astype("float32")

cikti_dosya = "mahmutlar_ndvi_2026_06_29.tif"

with rasterio.open(cikti_dosya, "w", **cikti_meta) as dst:
    dst.write(ndvi_kayit, 1)

print("\nNDVI raster kaydedildi:", cikti_dosya)